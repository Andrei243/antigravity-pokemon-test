using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using Xunit;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 31 · MU0: the modern sound (a synthesiser at 48 kHz with more voices, a room reverb, stereo width and the
/// Alola instruments) beside the DS sound, which must not move a sample. The DS songs are held to what they rendered
/// before the plan by a hash of their samples; the modern renderer is held to the music bus's loudness window and the
/// clash and click checks, on the one test tune (<c>tools/MusicRender/songs/mu0_island_route.mml</c>).
/// </summary>
public class ModernMusicTests
{
    /// <summary>The first six seconds of a song through its own player in the DS sound, as 16-bit samples hashed.</summary>
    private static string DsHash(string id, bool night = false, bool lowHp = false)
    {
        var player = new SongPlayer { Agitated = lowHp };
        player.Start(id is "sinnoh/twinleaf" or "johto/battle_wild" ? Fixtures.DsSong(id) : MusicLibrary.Get(id)!, night);
        var buffer = new float[Synthesizer.DsRate * 2 * 6];
        for (int done = 0; done < buffer.Length; done += 2048) player.Render(buffer.AsSpan(done, Math.Min(2048, buffer.Length - done)), 1f);
        return Hash(buffer);
    }

    private static string Hash(float[] samples)
    {
        var bytes = new byte[samples.Length * 4];
        Buffer.BlockCopy(samples, 0, bytes, 0, bytes.Length);
        return Convert.ToHexString(SHA256.HashData(bytes))[..16];
    }

    // Measured on the Windows machine (x64, .NET 10) before plan 31's first line was written. The maths library's
    // last bit may differ on another system, where the test says so and stops.
    private static readonly (string Id, bool Night, bool LowHp, string Hash)[] DsGoldens =
    {
        ("sinnoh/twinleaf", false, false, "E586F9622B92E55B"),
        ("sinnoh/twinleaf", true, false, "9BFF3DCA01034B38"),
        ("common/battle_wild", false, true, "38498E611AA8E7AA"),
        ("johto/battle_wild", false, false, "FC18D579BF508B52"),
        ("common/legendary/dialga", false, false, "B7050E938E36FEDF"),
        ("unova/battle_trainer", false, false, "E4B22568A87613CF"),
    };

    [Fact]
    public void TestTheDsSongsRenderToTheSampleAsBeforeThePlan()
    {
        if (!OperatingSystem.IsWindows()) Assert.Skip("the golden samples were measured on Windows");
        var wrong = new List<string>();
        foreach (var (id, night, lowHp, hash) in DsGoldens)
        {
            string now = DsHash(id, night, lowHp);
            if (now != hash) wrong.Add($"{id}{(night ? " night" : "")}{(lowHp ? " lowhp" : "")}: {now} (was {hash})");
        }
        Assert.True(wrong.Count == 0, string.Join("\n", wrong));
    }

    [Fact]
    public void TestTheDsSoundKeepsItsRateAndVoicesAndTheModernOneHasItsOwn()
    {
        var ds = new Synthesizer();
        Assert.Equal(SynthSound.Ds, ds.Sound);
        Assert.Equal(32768, ds.Rate);
        Assert.Equal(40, ds.VoiceCount);
        var modern = new Synthesizer(SynthSound.Modern);
        Assert.Equal(48000, modern.Rate);
        Assert.Equal(Synthesizer.ModernVoices, modern.VoiceCount);
        Assert.True(modern.VoiceCount > ds.VoiceCount);
        Assert.Equal(48000, new SongPlayer(SynthSound.Modern).Rate);
        Assert.Equal(Synthesizer.DsRate, new SongPlayer().Rate);
    }

    private static Song TestTune() =>
        Mml.Parse("mu0_island_route", File.ReadAllText(Path.Combine(Repository.Root, "tools", "MusicRender", "songs", "mu0_island_route.mml")));

    [Fact]
    public void TestTheHeaderNamesItsSoundAndItsRoomAndATrackItsWidth()
    {
        var song = TestTune();
        Assert.Equal(SynthSound.Modern, song.Sound);
        Assert.Equal(new RoomShape(RoomKind.Hall, 1.8f, RoomShape.Of(RoomKind.Hall, 1f).PreDelay, RoomShape.Of(RoomKind.Hall, 1f).Damping), song.Room);
        Assert.True(song.HasNight && song.HasLowHp);

        var made = Mml.Parse("t", "sound ds\nroom plate 1.2 predelay=0.01 damp=0.6\ntrack a strings width=0.4\n  c1 |\ntrack d kit\n  g4 d4 n4 w4 |\n");
        Assert.Equal(SynthSound.Ds, made.Sound);
        Assert.Equal(new RoomShape(RoomKind.Plate, 1.2f, 0.01f, 0.6f), made.Room);
        Assert.Equal(0.4f, made.Tracks[0].Width);
        Assert.Equal(new[] { Drum.HighConga, Drum.LowConga, Drum.Bongo, Drum.WoodBlock }, made.Tracks[1].Notes.Select(n => (Drum)n.Key));

        // A song that names neither is today's: no sound, no room, every track at full width
        var plain = Fixtures.DsSong("sinnoh/twinleaf");
        Assert.Null(plain.Sound);
        Assert.Null(plain.Room);
        Assert.All(plain.Tracks, t => Assert.Equal(1f, t.Width));

        Assert.Throws<FormatException>(() => Mml.Parse("t", "sound loud\ntrack a flute\n  c1 |\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("t", "room cave 2\ntrack a flute\n  c1 |\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("t", "room hall\ntrack a flute\n  c1 |\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("t", "room hall 2 size=3\ntrack a flute\n  c1 |\n"));
    }

    [Fact]
    public void TestOnlyTheLaterLegendariesTheTitleAndTheRemadeRegionsSongsNameASoundInTheirHeader()
    {
        // MU0 to MU6 named no sound in a song's header (a region's file names its folder's); MU7's later legendaries,
        // which live in common/legendary, name the modern sound in their own, and so do the title's two and Sinnoh's
        // remade ones (2026-12-24), and all of Kanto's (2026-12-26); no other song does
        Assert.All(MusicLibrary.All, s => Assert.Equal(IsLaterLegendary(s.Id) || IsTheTitles(s.Id) || IsSinnohsRemade(s.Id) || IsKantos(s.Id) ? SynthSound.Modern : (SynthSound?)null, s.Sound));
        Assert.All(SinnohsRemade, id => Assert.True(MusicLibrary.Exists(id), id));
        // and Sinnoh's folder holds no other song of notes
        Assert.Equal(SinnohsRemade.Order(), MusicLibrary.Ids.Where(id => id.StartsWith("sinnoh/") && MusicLibrary.Get(id) != null).Order());
    }

    /// <summary>
    /// Plan 31 · MU7: the wild-battle themes of the legendary and mythical Pokémon of Kalos on (generation 6 to 9), which
    /// <c>common/legendary</c> holds and which play in the modern sound by their own header.
    /// </summary>
    public static readonly string[] LaterLegendaryKeys =
    {
        "xerneas", "yveltal", "zygarde", "diancie", "hoopa", "volcanion",
        "type_null", "silvally", "tapu_koko", "tapu_lele", "tapu_bulu", "tapu_fini", "cosmog", "cosmoem", "solgaleo", "lunala",
        "necrozma", "magearna", "marshadow", "zeraora", "meltan", "melmetal",
        "zacian", "zamazenta", "eternatus", "kubfu", "urshifu", "zarude", "regieleki", "regidrago", "glastrier", "spectrier",
        "calyrex", "enamorus",
        "wo_chien", "chien_pao", "ting_lu", "chi_yu", "koraidon", "miraidon", "okidogi", "munkidori", "fezandipiti", "ogerpon",
        "terapagos", "pecharunt",
    };

    /// <summary>Kanto's songs, all remade in soul-jazz and funk, Johto's for a Japanese chamber ensemble and Hoenn's in tropical house and drum and bass (2026-12-26): in the modern sound by their own header.</summary>
    public static bool IsKantos(string id) => id.StartsWith("kanto/") || id.StartsWith("johto/") || id.StartsWith("hoenn/");

    /// <summary>The title's two songs, the opening's and the menu's: the game's own front, no region's, in the modern sound since 2026-12-24.</summary>
    public static bool IsTheTitles(string id) => id is "common/title" or "common/title_menu";

    /// <summary>
    /// Sinnoh's songs remade for an orchestra on 2026-12-24 and 25, in the modern sound by their own header: every town, route
    /// and place of its folder, its own nine battle themes, its own versions of ten of the everyday songs, of every eye theme,
    /// victory and fanfare, and the themes of its fourteen legendary and mythical Pokémon.
    /// </summary>
    public static readonly string[] SinnohsRemade =
        new[]
        {
            "twinleaf", "sandgem", "jubilife", "oreburgh", "floaroma", "eterna", "hearthome", "solaceon",
            "route201", "route202", "route203", "route205", "route206", "route209", "route210", "route216",
            "battle_wild", "battle_trainer", "battle_gym", "battle_rival", "battle_galactic", "battle_galactic_boss",
            "battle_elite_four", "battle_champion",
            "canalave", "celestic", "pastoria", "snowpoint", "sunyshore", "veilstone", "amity_square", "lab", "lake", "valor",
            "cave", "forest", "mine", "mt_coronet", "great_marsh", "distortion_world", "turnback_cave", "spear_pillar",
            "victory_road", "pokemon_league",
            "pokecenter", "pokemart", "gym", "surf", "bicycle", "evolution", "rowan", "intro", "assistant", "rival",
            "eye_boy", "eye_girl", "eye_kid", "eye_lady", "eye_rich", "eye_mountain", "eye_fighter", "eye_sport", "eye_fun",
            "eye_mystery", "eye_sailor", "eye_galactic", "eye_ace", "eye_elite_four", "eye_champion",
            "victory_wild", "victory_trainer", "victory_gym", "victory_galactic", "victory_galactic_boss", "victory_elite_four",
            "victory_champion",
            "fanfare_heal", "fanfare_item", "fanfare_levelup", "fanfare_pokemon", "fanfare_evolution", "fanfare_badge",
            "fanfare_tm", "fanfare_keyitem", "fanfare_medal",
            "battle_legendary", "legendary/uxie", "legendary/mesprit", "legendary/azelf", "legendary/dialga", "legendary/palkia",
            "legendary/heatran", "legendary/regigigas", "legendary/giratina", "legendary/cresselia", "legendary/phione",
            "legendary/manaphy", "legendary/darkrai", "legendary/shaymin", "legendary/arceus",
        }.Select(name => "sinnoh/" + name).ToArray();

    public static bool IsSinnohsRemade(string id) => SinnohsRemade.Contains(id);

    /// <summary>The battle themes of Sinnoh's legendary and mythical Pokémon, and its legendary battle's.</summary>
    public static IEnumerable<object[]> SinnohsLegends() =>
        SinnohsRemade.Where(id => id.StartsWith("sinnoh/legendary/") || id == "sinnoh/battle_legendary").Select(id => new object[] { id });

    [Theory]
    [MemberData(nameof(SinnohsLegends))]
    public void TestEachOfSinnohsLegendsRendersCleanlyInEveryArrangement(string id) => AssertCleanInEveryArrangement(id, battle: true);

    public static bool IsLaterLegendary(string id) =>
        id.StartsWith("common/legendary/") && LaterLegendaryKeys.Contains(id["common/legendary/".Length..]);

    public static IEnumerable<object[]> LaterLegendaries() => LaterLegendaryKeys.Select(k => new object[] { "common/legendary/" + k });

    [Fact]
    public void TestEveryLegendaryOfKalosOnHasAThemeInTheModernSound()
    {
        // The list is the data's: every legendary or mythical species of the games' generations 6 to 9 has its theme,
        // and every earlier one keeps the DS sound
        var later = PokemonDatabase.GetAll().Where(s => (s.Legendary || s.Mythical) && s.Generation >= 6)
            .Select(s => MusicDirector.LegendaryKey(s.Name)).OrderBy(k => k).ToList();
        Assert.Equal(LaterLegendaryKeys.OrderBy(k => k), later);
        foreach (var species in PokemonDatabase.GetAll().Where(s => s.Legendary || s.Mythical))
        {
            string? id = MusicDirector.WildBattleTheme(species, null, MusicLibrary.Exists);
            Assert.Equal($"common/legendary/{MusicDirector.LegendaryKey(species.Name)}", id);
            Assert.Equal(species.Generation >= 6 ? SynthSound.Modern : SynthSound.Ds, MusicLibrary.Get(id!)!.PlaysIn);
        }
    }

    [Theory]
    [MemberData(nameof(LaterLegendaries))]
    public void TestEachLaterLegendaryRendersCleanlyInTheModernSoundInEveryArrangement(string id) =>
        AssertCleanInEveryArrangement(id, battle: true);

    /// <summary>Kalos's League (plan 31 · MU7's set pieces): the Elite Four's and the Champion's battles, the victory and the Hall of Fame.</summary>
    [Theory]
    [InlineData("kalos/battle_elite_four")]
    [InlineData("kalos/battle_champion")]
    [InlineData("kalos/victory_champion")]
    [InlineData("kalos/hall_of_fame")]
    public void TestKalossLeagueSongsRenderCleanlyInTheModernSoundInEveryArrangement(string id)
    {
        Assert.Equal(SynthSound.Modern, MusicLibrary.Get(id)!.PlaysIn);
        AssertCleanInEveryArrangement(id, id.StartsWith("kalos/battle_"));
    }

    /// <summary>Kalos's later places (plan 23, on MU3's instruments): its towns, roads, caves, Victory Road, Team Flare's places and its battles.</summary>
    [Theory]
    [InlineData("kalos/lumiose")]
    [InlineData("kalos/seaside")]
    [InlineData("kalos/old_town")]
    [InlineData("kalos/laverre")]
    [InlineData("kalos/snowbelle")]
    [InlineData("kalos/route_late")]
    [InlineData("kalos/cave")]
    [InlineData("kalos/victory_road")]
    [InlineData("kalos/team_flare")]
    [InlineData("kalos/pokemon_village")]
    [InlineData("kalos/kiloude")]
    [InlineData("kalos/eye_galactic")]
    [InlineData("kalos/battle_galactic")]
    [InlineData("kalos/battle_galactic_boss")]
    public void TestKalossLaterSongsRenderCleanlyInTheModernSoundInEveryArrangement(string id)
    {
        Assert.Equal(SynthSound.Modern, MusicLibrary.Get(id)!.PlaysIn);
        AssertCleanInEveryArrangement(id, id.StartsWith("kalos/battle_"));
    }

    [Theory]
    [InlineData(SynthSound.Ds, false, false)]
    [InlineData(SynthSound.Modern, false, false)]
    [InlineData(SynthSound.Ds, true, false)]
    [InlineData(SynthSound.Modern, true, false)]
    [InlineData(SynthSound.Ds, false, true)]
    [InlineData(SynthSound.Modern, false, true)]
    public void TestTheTestTuneRendersCleanlyInTheMusicBusWindowInBothSounds(SynthSound sound, bool night, bool lowHp)
    {
        var song = TestTune();
        var samples = OfflineMaster.Render(song, sound, 12, out var player, night, lowHp);
        int rate = sound == SynthSound.Modern ? 48000 : 32768;
        Assert.Equal(rate * 12 * 2, samples.Length);
        Assert.All(samples, s => Assert.True(float.IsFinite(s)));
        Assert.True(samples.Max(MathF.Abs) < 1f, "clips");
        var (low, high) = Loudness.Target(AudioBus.Music);
        double loud = Loudness.Of(samples, 2, rate);
        Assert.True(loud >= low && loud <= high, $"{sound} measures {loud:0.0} dB, outside {low} to {high}");
        // Enough voices: no note cut another short
        Assert.Equal(0, player.VoicesStolen);
    }

    [Fact]
    public void TestTheModernSoundMeasuresAsLoudAsTheDsOneAndIsWider()
    {
        var song = TestTune();
        var ds = OfflineMaster.Render(song, SynthSound.Ds, 12);
        var modern = OfflineMaster.Render(song, SynthSound.Modern, 12);
        double a = Loudness.Of(ds, 2, 32768), b = Loudness.Of(modern, 2, 48000);
        Assert.True(Math.Abs(a - b) < 1.5, $"DS {a:0.0} dB, modern {b:0.0} dB");
        Assert.True(Side(modern) > Side(ds), $"modern side {Side(modern):0.000}, DS side {Side(ds):0.000}");

        // The share of the sound that differs between the two sides
        static double Side(float[] s)
        {
            double mid = 0, side = 0;
            for (int i = 0; i < s.Length; i += 2)
            {
                double m = (s[i] + s[i + 1]) * 0.5, d = (s[i] - s[i + 1]) * 0.5;
                mid += m * m;
                side += d * d;
            }
            return side / (mid + side);
        }
    }

    [Theory]
    [InlineData(SynthSound.Ds)]
    [InlineData(SynthSound.Modern)]
    public void TestTheLoopsJoinIsNoLouderAStepThanTheLoopsOwnStart(SynthSound sound)
    {
        // MusicRender's join check: the largest step between two samples round the wrap, against the same where the
        // loop starts the first time through
        var song = TestTune();
        double perTick = song.SecondsPerTick(false);
        var samples = OfflineMaster.Render(song, sound, song.Duration() + 1.0);
        int rate = sound == SynthSound.Modern ? 48000 : 32768;
        float join = LargestStep(samples, (int)(song.EndTick * perTick * rate), rate);
        float start = LargestStep(samples, (int)(song.LoopTick * perTick * rate), rate);
        Assert.True(join <= start * 1.5f + 0.02f, $"join {join:0.000}, loop start {start:0.000}");
    }

    private static float LargestStep(float[] stereo, int at, int rate)
    {
        int reach = rate * 3 / 1000, frames = stereo.Length / 2;
        float largest = 0f;
        for (int i = Math.Max(1, at - reach); i < Math.Min(frames, at + reach); i++)
            for (int ch = 0; ch < 2; ch++) largest = MathF.Max(largest, MathF.Abs(stereo[i * 2 + ch] - stereo[(i - 1) * 2 + ch]));
        return largest;
    }

    [Theory]
    [InlineData(false, false)]
    [InlineData(true, false)]
    [InlineData(false, true)]
    public void TestTheTestTuneHasNoClashes(bool lowHp, bool giant)
    {
        // MusicRender's clash check: two parts a minor second or ninth apart where one starts on a beat and lasts an eighth
        var song = TestTune();
        var pitched = song.Tracks.Where(t => !t.IsDrums && t.When != (lowHp ? TrackWhen.NotLowHp : TrackWhen.LowHp)
            && t.When != (giant ? TrackWhen.NotGiant : TrackWhen.Giant)).ToList();
        var found = new List<string>();
        foreach (var a in pitched)
            foreach (var na in a.Notes.Where(n => n.Tick % Song.TicksPerQuarter == 0 && n.Length >= Song.TicksPerWhole / 8))
                foreach (var b in pitched.Where(b => !ReferenceEquals(a, b)))
                    foreach (var nb in b.Notes.Where(n => n.Tick <= na.Tick && n.Tick + n.Gate > na.Tick))
                    {
                        int iv = Math.Abs(na.Key + 12 * a.Instrument.OctaveShift - nb.Key - 12 * b.Instrument.OctaveShift);
                        if (iv % 12 == 1 && iv < 24) found.Add($"{a.Name} vs {b.Name} at tick {na.Tick}");
                    }
        Assert.Empty(found);
    }

    [Theory]
    [InlineData("ukulele")]
    [InlineData("slideguitar")]
    [InlineData("steeldrum")]
    [InlineData("logdrum")]
    [InlineData("warmpad")]
    [InlineData("musette")]
    [InlineData("harpsichord")]
    [InlineData("nylonguitar")]
    [InlineData("cello")]
    [InlineData("orchestra")]
    [InlineData("bambooflute")]
    [InlineData("cornet")]
    [InlineData("bagpipe")]
    [InlineData("pipedrone")]
    [InlineData("fiddle")]
    [InlineData("tinwhistle")]
    [InlineData("bodhran")]
    [InlineData("stadiumorgan")]
    [InlineData("driveguitar")]
    [InlineData("flamencoguitar")]
    [InlineData("mutedtrumpet")]
    [InlineData("castanets")]
    [InlineData("cajon")]
    [InlineData("nai")]
    [InlineData("caval")]
    [InlineData("cimbalom")]
    [InlineData("cobza")]
    [InlineData("bucium")]
    public void TestEachAlolaInstrumentPlaysCleanlyAtTheBanksLevelInBothSounds(string name)
    {
        // As MusicRender --calibrate measures: quarter notes round middle C, dry; every instrument of the bank sits near −21 dB
        var inst = InstrumentBank.Get(name)!;
        foreach (var sound in new[] { SynthSound.Ds, SynthSound.Modern })
        {
            var synth = new Synthesizer(sound) { ReverbLevel = 0f };
            int n = synth.Rate * 4, step = synth.Rate / 2;
            var buf = new float[n * 2];
            int[] keys = { 60, 64, 67, 72 };
            for (int done = 0, k = 0; done < n; done += step, k++)
            {
                synth.NoteOn(inst, keys[k % keys.Length], 100 / 127f, step * 7 / 8, 0f, 0.8f, 0f);
                synth.Render(buf.AsSpan(done * 2, Math.Min(step, n - done) * 2));
            }
            Assert.All(buf, s => Assert.True(float.IsFinite(s)));
            double ss = 0;
            foreach (float x in buf) ss += x * x;
            double db = 20 * Math.Log10(Math.Sqrt(ss / buf.Length));
            Assert.InRange(db, -25.0, -17.0);
            // A note starts and ends at nothing: the first sample is silent and the last ones have died away
            Assert.True(MathF.Abs(buf[0]) < 0.02f && MathF.Abs(buf[1]) < 0.02f, $"{name} in {sound} starts at {buf[0]}");
        }
    }

    [Fact]
    public void TestHandDrumsPlayAndFallSilent()
    {
        foreach (var sound in new[] { SynthSound.Ds, SynthSound.Modern })
            foreach (var drum in new[] { Drum.HighConga, Drum.LowConga, Drum.Bongo, Drum.WoodBlock })
            {
                var synth = new Synthesizer(sound) { ReverbLevel = 0f };
                synth.NoteOn(InstrumentBank.Get("kit")!, (int)drum, 0.8f, synth.Rate / 4, 0f, 0.8f, 0f);
                var buf = new float[synth.Rate * 2];
                synth.Render(buf);
                Assert.True(buf.Max(MathF.Abs) > 0.05f, $"{drum} in {sound} is silent");
                Assert.True(buf.Max(MathF.Abs) < 1f, $"{drum} in {sound} clips");
                Assert.Equal(0, synth.ActiveVoices);
            }
    }

    [Fact]
    public void TestAHarderNoteIsBrighterInTheModernSoundOnly()
    {
        // Velocity reaches tone in the modern sound: the share of a note's energy above 2 kHz rises with it
        var trumpet = InstrumentBank.Get("trumpet")!;
        double Bright(SynthSound sound, float velocity)
        {
            var synth = new Synthesizer(sound) { ReverbLevel = 0f };
            synth.NoteOn(trumpet, 60, velocity, synth.Rate / 2, 0f, 0.8f, 0f);
            var buf = new float[synth.Rate / 4 * 2];
            synth.Render(buf);
            // A first difference is a crude high-pass: its energy over the signal's
            double all = 0, high = 0;
            for (int i = 2; i < buf.Length; i += 2)
            {
                all += buf[i] * buf[i];
                double d = buf[i] - buf[i - 2];
                high += d * d;
            }
            return high / all;
        }
        Assert.True(Bright(SynthSound.Modern, 1f) > Bright(SynthSound.Modern, 0.3f) * 1.1);
        Assert.Equal(Bright(SynthSound.Ds, 1f), Bright(SynthSound.Ds, 0.3f), 6);
    }

    /// <summary>Alola's songs (plan 31 · MU4): every file of <c>music/alola/</c>.</summary>
    public static IEnumerable<object[]> AlolaSongs() =>
        MusicLibrary.All.Where(s => s.Id.StartsWith("alola/")).Select(s => s.Id).OrderBy(id => id).Select(id => new object[] { id });

    [Fact]
    public void TestAlolaHasItsSongsAndPlaysThemInTheModernSoundOnceItsRegionNamesIt()
    {
        // The roles a region needs, and its first field songs. There is no Alola region file yet: plan 23's Alola
        // sessions write it with "sound": "modern", so until then the folder names no sound and no song names its own
        var ids = MusicLibrary.All.Where(s => s.Id.StartsWith("alola/")).Select(s => s.Id).ToHashSet();
        foreach (var role in new[] { "battle_wild", "battle_trainer", "battle_gym", "battle_rival", "victory_wild", "victory_trainer",
                     "victory_gym", "eye_boy", "eye_girl", "rival", "pokecenter", "pokemart", "route1", "hauoli", "iki_town", "trial" })
            Assert.Contains("alola/" + role, ids);
        Assert.All(MusicLibrary.All.Where(s => s.Id.StartsWith("alola/")), s => Assert.Null(s.Sound));
        var sounds = MusicLibrary.RegionSounds(new[] { new RegionFile { Id = "Alola", Folder = "alola", Sound = "modern" } });
        Assert.Equal(SynthSound.Modern, MusicLibrary.SoundOfFolder("alola/route1", sounds));
    }

    [Theory]
    [MemberData(nameof(AlolaSongs))]
    public void TestEachAlolaSongRendersCleanlyInTheModernSoundInEveryArrangement(string id) => RendersCleanlyInEveryArrangement(id);

    /// <summary>Galar's songs (plan 31 · MU5): every file of <c>music/galar/</c>.</summary>
    public static IEnumerable<object[]> GalarSongs() =>
        MusicLibrary.All.Where(s => s.Id.StartsWith("galar/")).Select(s => s.Id).OrderBy(id => id).Select(id => new object[] { id });

    [Fact]
    public void TestGalarHasItsSongsAndPlaysThemInTheModernSoundOnceItsRegionNamesIt()
    {
        // The roles a region needs, and its first field songs. There is no Galar region file yet: plan 23's Galar
        // sessions write it with "sound": "modern", so until then the folder names no sound and no song names its own
        var ids = MusicLibrary.All.Where(s => s.Id.StartsWith("galar/")).Select(s => s.Id).ToHashSet();
        foreach (var role in new[] { "battle_wild", "battle_trainer", "battle_gym", "battle_rival", "victory_wild", "victory_trainer",
                     "victory_gym", "eye_boy", "eye_girl", "rival", "pokecenter", "pokemart", "route1", "postwick", "wedgehurst",
                     "wild_area", "stadium" })
            Assert.Contains("galar/" + role, ids);
        Assert.All(MusicLibrary.All.Where(s => s.Id.StartsWith("galar/")), s => Assert.Null(s.Sound));
        var sounds = MusicLibrary.RegionSounds(new[] { new RegionFile { Id = "Galar", Folder = "galar", Sound = "modern" } });
        Assert.Equal(SynthSound.Modern, MusicLibrary.SoundOfFolder("galar/wild_area", sounds));
    }

    [Theory]
    [MemberData(nameof(GalarSongs))]
    public void TestEachGalarSongRendersCleanlyInTheModernSoundInEveryArrangement(string id) => RendersCleanlyInEveryArrangement(id);

    /// <summary>Paldea's songs (plan 31 · MU6): every file of <c>music/paldea/</c>.</summary>
    public static IEnumerable<object[]> PaldeaSongs() =>
        MusicLibrary.All.Where(s => s.Id.StartsWith("paldea/")).Select(s => s.Id).OrderBy(id => id).Select(id => new object[] { id });

    [Fact]
    public void TestPaldeaHasItsSongsAndPlaysThemInTheModernSoundOnceItsRegionNamesIt()
    {
        // As Galar's: the region's file names the sound (plan 34 · PD1), and no song names its own
        var ids = MusicLibrary.All.Where(s => s.Id.StartsWith("paldea/")).Select(s => s.Id).ToHashSet();
        foreach (var role in new[] { "battle_wild", "battle_trainer", "battle_gym", "battle_rival", "victory_wild", "victory_trainer",
                     "victory_gym", "eye_boy", "eye_girl", "rival", "pokecenter", "pokemart", "cabo_poco", "south_province",
                     "mesagoza", "academy", "gym" })
            Assert.Contains("paldea/" + role, ids);
        Assert.All(MusicLibrary.All.Where(s => s.Id.StartsWith("paldea/")), s => Assert.Null(s.Sound));
        var sounds = MusicLibrary.RegionSounds(new[] { new RegionFile { Id = "Paldea", Folder = "paldea", Sound = "modern" } });
        Assert.Equal(SynthSound.Modern, MusicLibrary.SoundOfFolder("paldea/mesagoza", sounds));
    }

    [Theory]
    [MemberData(nameof(PaldeaSongs))]
    public void TestEachPaldeaSongRendersCleanlyInTheModernSoundInEveryArrangement(string id) =>
        // The songs the sound map gives one fighter's battle are battle themes whatever they are called (star_mela)
        RendersCleanlyInEveryArrangement(id, id.Contains("/battle_") || SoundMap.BattleSongs.Values.Any(songs => songs.Contains(id["paldea/".Length..])));

    /// <summary>
    /// A song of a later region in the modern sound, in every arrangement it has (day, night, red, giant, both): in the
    /// music bus's window, unclipped, no voice cut short and no clash. A battle theme must have its low-HP and giant arrangements.
    /// </summary>
    private static void AssertCleanInEveryArrangement(string id, bool battle) => RendersCleanlyInEveryArrangement(id, battle);

    private static void RendersCleanlyInEveryArrangement(string id, bool? battleIs = null)
    {
        var song = MusicLibrary.Get(id)!;
        bool battle = battleIs ?? id.Contains("/battle_");
        var arrangements = new List<(bool Night, bool LowHp, bool Giant)> { (false, false, false) };
        if (song.Tracks.Any(t => t.NightInstrument != null)) arrangements.Add((true, false, false));
        if (battle)
        {
            Assert.True(song.LowHpTempo > 1.0);
            Assert.Contains(song.Tracks, t => t.When == TrackWhen.LowHp);
            Assert.True(song.HasGiant);
            arrangements.Add((false, true, false));
            arrangements.Add((false, false, true));
            arrangements.Add((false, true, true));
        }
        var (low, high) = Loudness.Target(AudioBus.Music);
        foreach (var (night, lowHp, giant) in arrangements)
        {
            string what = $"{id}{(night ? " at night" : "")}{(lowHp ? " in the red" : "")}{(giant ? " with a giant" : "")}";
            var samples = OfflineMaster.Render(song, SynthSound.Modern, 10, out var player, night, lowHp, giant);
            Assert.All(samples, s => Assert.True(float.IsFinite(s)));
            Assert.True(samples.Max(MathF.Abs) < 1f, $"{what} clips");
            double loud = Loudness.Of(samples, 2, Synthesizer.ModernRate);
            Assert.True(loud >= low && loud <= high, $"{what} measures {loud:0.0} dB, outside {low} to {high}");
            Assert.Equal(0, player.VoicesStolen);
            // MusicRender's clash check, in the arrangement played
            var pitched = song.Tracks.Where(t => !t.IsDrums && t.When != (lowHp ? TrackWhen.NotLowHp : TrackWhen.LowHp)
                && t.When != (giant ? TrackWhen.NotGiant : TrackWhen.Giant)).ToList();
            foreach (var a in pitched)
                foreach (var na in a.Notes.Where(n => n.Tick % Song.TicksPerQuarter == 0 && n.Length >= Song.TicksPerWhole / 8))
                    foreach (var b in pitched.Where(b => !ReferenceEquals(a, b)))
                        foreach (var nb in b.Notes.Where(n => n.Tick <= na.Tick && n.Tick + n.Gate > na.Tick))
                        {
                            int iv = Math.Abs(na.Key + 12 * a.Instrument.OctaveShift - nb.Key - 12 * b.Instrument.OctaveShift);
                            Assert.False(iv % 12 == 1 && iv < 24, $"{what}: {a.Name} clashes with {b.Name} at tick {na.Tick}");
                        }
        }
    }
}
