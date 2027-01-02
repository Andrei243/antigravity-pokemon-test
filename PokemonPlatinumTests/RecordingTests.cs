using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

[CollectionDefinition("Recordings", DisableParallelization = true)] public class RecordingsCollection { }

/// <summary>
/// Plan 16 · T19: recorded play and a game that repeats. A recording's file reads back as it was written, its frames
/// play back as they were recorded, the hash of what decides play moves with a step and not with time passing, and a
/// headless game fed ten minutes of seeded actions from the title, recorded, then played back twice, ends with the
/// same save and the same hashes all three times; a reading of the computer's clock put into a replay is named by the
/// second it parts at, and a recording of other data is refused. It seeds the dice and holds the clock, so it runs alone.
/// </summary>
[Collection("Recordings")]
public class RecordingTests
{
    private const float Frame = 1f / 60f;
    private static readonly DateTime Start = new(2026, 6, 1, 9, 30, 0, DateTimeKind.Utc);

    private static InputRecording Sample()
    {
        var recording = new InputRecording
        {
            GameVersion = "0.1.0",
            DataVersion = GameDataFiles.Version,
            Seed = 4242,
            Settings = new GameSettings { Muted = true, TextSpeed = TextSpeed.Fast }.InForce(),
            Offset = TimeSpan.FromHours(3),
            Region = "Kanto",
            Saves = new Dictionary<string, byte[]> { ["save1.json"] = new byte[] { 1, 2, 3 }, ["settings.json"] = "{}"u8.ToArray() }
        };
        for (int i = 0; i < 200; i++)
            recording.Frames.Add(new InputFrame(Frame * (1 + i % 3), Start.AddSeconds(i).Ticks, new ActionFrame((uint)i * 7u, (uint)i % 5u), (WindowEvents)(i % 4)));
        recording.Checkpoints.Add(new MovieCheckpoint(59, 1.01, new uint[] { 1, 2, 3, 4, 5, 6, 7 }));
        recording.Checkpoints.Add(new MovieCheckpoint(119, 2.02, new uint[] { 9, 8, 7, 6, 5, 4, 3 }));
        return recording;
    }

    [Fact]
    public void ARecordingsFileReadsBackAsItWasWritten()
    {
        var recording = Sample();
        using var stream = new MemoryStream();
        recording.Write(stream);
        stream.Position = 0;
        var back = InputRecording.Read(stream);

        Assert.Equal(recording.Format, back.Format);
        Assert.Equal(recording.GameVersion, back.GameVersion);
        Assert.Equal(recording.DataVersion, back.DataVersion);
        Assert.Equal(recording.Seed, back.Seed);
        Assert.Equal(recording.Settings, back.Settings);
        Assert.Equal(recording.Offset, back.Offset);
        Assert.Equal(recording.Region, back.Region);
        Assert.Equal(recording.Saves.Keys.OrderBy(k => k), back.Saves.Keys.OrderBy(k => k));
        foreach (var (name, bytes) in recording.Saves) Assert.Equal(bytes, back.Saves[name]);
        Assert.Equal(recording.Frames, back.Frames);
        Assert.Equal(recording.Checkpoints.Select(c => (c.Frame, c.Seconds, string.Join(",", c.Hash))),
            back.Checkpoints.Select(c => (c.Frame, c.Seconds, string.Join(",", c.Hash))));
        // The options come back as they were in force
        var settings = GameSettings.FromJson(back.Settings);
        Assert.True(settings.Muted);
        Assert.Equal(TextSpeed.Fast, settings.TextSpeed);
        // Gzipped: two hundred frames of twenty-one bytes and a header in well under their size
        Assert.True(stream.Length < 200 * 21, $"{stream.Length} bytes");
    }

    [Fact]
    public void TheMovieSourceGivesBackExactlyWhatWasRecorded()
    {
        var recording = Sample();
        var source = new MovieSource(recording);
        var given = new List<InputFrame>();
        // Whatever the loop measures, a recording's own seconds are given
        while (source.Next(0.1f) is { } frame) given.Add(frame);
        Assert.Equal(recording.Frames, given);
        Assert.True(source.Done);
        Assert.Null(source.Next(0.1f));
        Assert.Equal(new DateTime(Start.AddSeconds(5).Ticks, DateTimeKind.Utc), given[5].Utc);
    }

    [Fact]
    public void AHeldReadingIsTheClocksForTheFrame()
    {
        try
        {
            WallClock.Hold(Start, TimeSpan.FromHours(2));
            Assert.Equal(Start, WallClock.UtcNow);
            Assert.Equal(Start.AddHours(2).Ticks, WallClock.Local.Ticks);
            Assert.Equal(11.5f, GameClock.Hour, 3);
            Assert.Equal(new DateTime(2026, 6, 1), GameClock.Today);
            // A tool's fixed moment still wins
            WallClock.Fixed = new DateTime(2000, 1, 1, 6, 0, 0);
            Assert.Equal(2000, WallClock.Local.Year);
        }
        finally
        {
            WallClock.Fixed = null;
            WallClock.LetGo();
        }
        Assert.Null(WallClock.Held);
    }

    [Fact]
    public void ARecordingsFilesAreLaidOnlyUnderTheNamesTheTitleReads()
    {
        // A report is a file someone else may send (--replay): a name that is rooted, or climbs out of the folder
        // with "..", is no file of the title's, and nothing of such a recording is written anywhere
        string root = Path.Combine(Path.GetTempPath(), "recording-names-" + Guid.NewGuid().ToString("N"));
        string replayed = Path.Combine(root, "replayed");
        Directory.CreateDirectory(root);
        try
        {
            foreach (string name in new[] { Path.Combine("..", "escaped.json"), Path.Combine(root, "rooted.json"), "notes.txt", "sub/save1.json" })
            {
                var crafted = new InputRecording
                {
                    GameVersion = "t", DataVersion = GameDataFiles.Version,
                    Saves = { ["save1.json"] = new byte[] { 9 }, [name] = new byte[] { 1, 2, 3 } }
                };
                using var stream = new MemoryStream();
                crafted.Write(stream);
                stream.Position = 0;
                var read = InputRecording.Read(stream);
                Assert.Contains("never reads", read.Refusal());
                Assert.Throws<RecordingRefusedException>(() => new MoviePlayer(read));
                Assert.Throws<InvalidDataException>(() => read.LaySaves(replayed));
                // Not even the good file beside the stray one was laid
                Assert.False(Directory.Exists(replayed) && Directory.EnumerateFileSystemEntries(replayed).Any(), $"something was laid for {name}");
                Assert.False(File.Exists(Path.Combine(root, "escaped.json")), "a file was written outside the replay's folder");
                Assert.False(File.Exists(Path.Combine(root, "rooted.json")), "a rooted name was written");
            }
            // Every name the title reads is laid, as before
            var whole = new InputRecording { GameVersion = "t", DataVersion = GameDataFiles.Version };
            foreach (string name in InputRecording.TitleFiles) whole.Saves[name] = new byte[] { 7 };
            Assert.Null(whole.Refusal());
            whole.LaySaves(replayed);
            Assert.Equal(InputRecording.TitleFiles.Order(), Directory.GetFiles(replayed).Select(Path.GetFileName).Order());
            Assert.Contains("save1.json", InputRecording.TitleFiles);
            Assert.Contains("autosave.bak", InputRecording.TitleFiles);
        }
        finally
        {
            try { Directory.Delete(root, true); } catch (IOException) { }
        }
    }

    [Theory]
    [InlineData(-1)]
    [InlineData(int.MaxValue)]
    public void ARecordingWhoseCountsAreImpossibleIsToldAsDamaged(int count)
    {
        // The header as Write lays it, with the number of the title's files replaced: read on trust, a negative count
        // threw from inside the reader and a huge one asked for gigabytes, neither of which --replay catches
        using var stream = new MemoryStream();
        using (var zip = new System.IO.Compression.GZipStream(stream, System.IO.Compression.CompressionLevel.Fastest, leaveOpen: true))
        using (var w = new BinaryWriter(zip, System.Text.Encoding.UTF8))
        {
            w.Write("PPMOVIE");
            w.Write(InputRecording.FormatVersion);
            w.Write("t");
            w.Write(GameDataFiles.Version);
            w.Write(1);
            w.Write("{}");
            w.Write(0L);
            w.Write("");
            w.Write(count);
        }
        stream.Position = 0;
        var damaged = Assert.Throws<InvalidDataException>(() => InputRecording.Read(stream));
        Assert.Contains("damaged", damaged.Message);
    }

    [Fact]
    public void ARecordingOfOtherDataIsRefusedWithItsReason()
    {
        var other = new InputRecording { DataVersion = "0123456789abcdef" };
        Assert.Contains("other data", other.Refusal());
        var refused = Assert.Throws<RecordingRefusedException>(() => new MoviePlayer(other));
        Assert.Contains("0123456789abcdef", refused.Message);

        var newer = new InputRecording { Format = InputRecording.FormatVersion + 1, DataVersion = GameDataFiles.Version };
        Assert.Contains("newer", newer.Refusal());
        Assert.Null(Sample().Refusal());
    }

    [Fact]
    public void NoWorkerDrawsFromTheDice()
    {
        // A seeded generator is no safe thing to share between threads: the dice are drawn on the game's own thread
        // alone, and what bakes, meshes and synthesises on workers (the Graphics and Audio folders) keeps its own
        var engine = Path.Combine(Repository.Root, "PokemonPlatinumEngine");
        var drawing = new[] { "Graphics", "Audio" }
            .SelectMany(folder => Directory.EnumerateFiles(Path.Combine(engine, folder), "*.cs", SearchOption.AllDirectories))
            .Where(file => File.ReadAllText(file).Contains("Dice."))
            .Select(file => Path.GetRelativePath(engine, file)).ToList();
        Assert.True(drawing.Count == 0, "Drawn from the dice off the game's thread: " + string.Join(", ", drawing));
    }

    [Fact]
    public void TheHashMovesWithAStepAndNotWithTimePassing()
    {
        Sandbox(folder =>
        {
            // A festival turns its flag on with the calendar, so the date is pinned to an ordinary day
            GameClock.FixedDate = new DateTime(2026, 6, 1);
            Dice.Seed(5);
            var engine = new GameEngine(new GameSettings { Muted = true });
            engine.InitializeHeadless();
            engine.PeopleStayPut = true;
            engine.NewGameRegion = "Sinnoh";
            engine.StartNewGame();
            var game = engine.Drive;
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 30));
            game.Place(MapDatabase.Get("Sinnoh"), 116, 886, Direction.Down);
            game.TrainersLookOnArrival = false;
            game.State = GameState.Overworld;

            var before = StateHash.Of(game.Flow);
            for (int f = 0; f < 90; f++) { InputManager.Feed(ActionFrame.None); engine.Update(Frame); }
            InputManager.Feed(null);
            // Time passed (play time, the field's life, the clock) and nothing that decides play moved
            Assert.Empty(StateHash.Parted(before, StateHash.Of(game.Flow)));

            int x = game.Player.GridX, y = game.Player.GridY;
            var open = new[] { Direction.Down, Direction.Up, Direction.Left, Direction.Right }
                .First(d => game.Map.IsWalkable(x + (d == Direction.Right ? 1 : d == Direction.Left ? -1 : 0), y + (d == Direction.Down ? 1 : d == Direction.Up ? -1 : 0)));
            engine.Steering = (open, false);
            for (int f = 0; f < 60 && (game.Player.GridX, game.Player.GridY) == (x, y); f++) { InputManager.Feed(ActionFrame.None); engine.Update(Frame); }
            engine.Steering = null;
            InputManager.Feed(null);
            Assert.NotEqual((x, y), (game.Player.GridX, game.Player.GridY));
            Assert.Contains("place", StateHash.Parted(before, StateHash.Of(game.Flow)));
        });
    }

    [Fact]
    public void ARecordedGamePlayedBackTwiceEndsInTheSameSave()
    {
        const int Frames = 60 * 600; // ten minutes of game time
        InputRecording? recording = null;
        string recorded = "", first = "", second = "";
        List<MovieCheckpoint>? firstRows = null, secondRows = null;

        Sandbox(folder =>
        {
            // Recorded: a headless game from the title, fed seeded actions (the confirm and start buttons pressed now
            // and then for the first minutes, which take it through the title and the introduction, then the key fuzzer)
            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 777, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh" };
            engine.InitializeHeadless();
            var fuzzer = new KeyFuzzer(31);
            var source = new ListInput(f => f >= Frames ? null : Actions(f, fuzzer), Start);
            while (source.Next(Frame) is { } frame) recorder.Step(engine, frame);
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.NotNull(recording);
        // The actions took the game past the title into a game of its own, which is what the save compared below is of
        Assert.True(recorded.Contains("\"CurrentMapName\""), recorded[..Math.Min(400, recorded.Length)]);
        Assert.Equal(Frames, recording!.Frames.Count);
        Assert.InRange(recording.Checkpoints.Count, 599, 600);

        // Through its file, as a recording is played back by anyone
        using (var stream = new MemoryStream())
        {
            recording.Write(stream);
            stream.Position = 0;
            recording = InputRecording.Read(stream);
        }

        Sandbox(folder => (first, firstRows) = PlayBack(recording, folder));
        Sandbox(folder => (second, secondRows) = PlayBack(recording, folder));

        Assert.Equal(recorded, first);
        Assert.Equal(recorded, second);
        Assert.Equal(Rows(recording.Checkpoints), Rows(firstRows!));
        Assert.Equal(Rows(recording.Checkpoints), Rows(secondRows!));
    }

    [Fact]
    public void AGameWhoseRegionsWereBuiltTogetherPlaysBackTheSame()
    {
        // The game itself builds its regions several at once, each from a seed of its own (MapDatabase.Initialize(true)):
        // its recording says so, and a replay, which builds them the same way, comes to the same rows and the same save
        const int Frames = 60 * 240;
        InputRecording? recording = null;
        string recorded = "", played = "";
        List<MovieCheckpoint>? rows = null;

        Sandbox(folder =>
        {
            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 4242, fixFrameClock: true, regionsTogether: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh", RegionsTogether = recorder.Recording.RegionsTogether };
            engine.InitializeHeadless();
            var fuzzer = new KeyFuzzer(8);
            var source = new ListInput(f => f >= Frames ? null : Actions(f, fuzzer), Start);
            while (source.Next(Frame) is { } frame) recorder.Step(engine, frame);
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.True(recording!.RegionsTogether);
        using (var stream = new MemoryStream())
        {
            recording.Write(stream);
            stream.Position = 0;
            recording = InputRecording.Read(stream);
        }
        Assert.True(recording.RegionsTogether);

        Sandbox(folder => (played, rows) = PlayBack(recording, folder));
        Assert.Equal(recorded, played);
        Assert.Equal(Rows(recording.Checkpoints), Rows(rows!));
    }

    [Fact]
    public void AReadingOfTheClockPutIntoAReplayIsNamedByTheSecondItPartsAt()
    {
        InputRecording? recording = null;
        Sandbox(folder =>
        {
            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 99, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh" };
            engine.InitializeHeadless();
            // (Nothing pressed: the title plays, and nothing a new game sets would cover the money changed below)
            var source = new ListInput(f => f >= 60 * 10 ? null : ActionFrame.None, Start);
            while (source.Next(Frame) is { } frame) recorder.Step(engine, frame);
            recording = recorder.Recording;
            Movie.Release();
        });

        MovieParting? parting = null;
        Sandbox(folder =>
        {
            var player = new MoviePlayer(recording!);
            var engine = player.Prepare(folder);
            // Four and a bit seconds in, something reads the computer's own clock and lets it change the money: a stray
            // clock as one would be found in the engine
#pragma warning disable RS0030
            player.PlayToEnd(engine, f => { if (f == 260) engine.Drive.Money += 1 + (int)(DateTime.UtcNow.Ticks % 7); });
#pragma warning restore RS0030
            parting = player.Parted;
            Movie.Release();
        });
        Assert.NotNull(parting);
        Assert.Equal(5, (int)Math.Floor(parting!.Seconds));
        Assert.Contains("money", parting.Groups);
        Assert.Contains("5", parting.ToString());
    }

    /// <summary>
    /// A session with a battle in real time in it (plan 49 · LB6): the Lumiose era set down at the same frame of the
    /// recording and of its replay, a trainer's battle begun, and the pad mashed through it, its stick, its moves and its
    /// menus. Every second's row, where everyone stands on the arena in it, and the game it ends in are the same.
    /// </summary>
    [Fact]
    public void ASessionWithABattleInRealTimePlaysBackTheSame()
    {
        const int Frames = 60 * 90, Begins = 5;
        LiveBattle? fought = null, played = null;
        InputRecording? recording = null;
        string recorded = "", again = "";

        static void SetDown(GameEngine engine)
        {
            engine.PeopleStayPut = true;
            engine.StartNewGame();
            var game = engine.Drive;
            game.TrainersLookOnArrival = false;
            game.Story.SetVar("VAR_ZA_STORY", 1);
            game.Story.Set("FLAG_ZA_STORY_BEGUN");
            game.Place(MapDatabase.Get("LumioseZA"), 140, 131, Direction.Right);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Lucario")!, 40));
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Garchomp")!, 50));
            game.State = GameState.Overworld;
            var lida = new Trainer { Id = "live_session", Name = "Lida", TrainerClass = "Ace Trainer" };
            foreach (string name in new[] { "Avalugg", "Goodra", "Steelix" }) lida.Party.Add(new Pokemon(PokemonDatabase.Get(name)!, 50));
            game.StartTrainerBattle(new NPC { Name = "Lida", NpcType = "ace_trainer_f", TrainerData = lida });
        }

        // (the first of twelve mashers under whom the battle goes on a while: one may stand in a menu through most of its minute
        // and a half, and which one does moves with every person put on the maps)
        for (int masher = 17; masher < 29 && !(fought?.Tick > 300); masher++) Sandbox(folder =>
        {
            fought = null;
            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Lumiose", seed: 4949, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Lumiose" };
            engine.InitializeHeadless();
            var fuzzer = new KeyFuzzer(masher);
            int at = 0;
            var source = new ListInput(f => f >= Frames ? null : f < Begins ? ActionFrame.None : fuzzer.Next(), Start);
            while (source.Next(Frame) is { } frame)
            {
                if (at++ == Begins) SetDown(engine);
                recorder.Step(engine, frame);
                fought ??= engine.Drive.Battle?.Clock;
            }
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.NotNull(fought);
        Assert.True(fought!.Tick > 300, $"only {fought.Tick} ticks of it were played");
        using (var stream = new MemoryStream())
        {
            recording!.Write(stream);
            stream.Position = 0;
            recording = InputRecording.Read(stream);
        }
        Sandbox(folder =>
        {
            var player = new MoviePlayer(recording);
            var engine = player.Prepare(folder);
            player.PlayToEnd(engine, f =>
            {
                played ??= engine.Drive.Battle?.Clock;
                if (f == Begins) SetDown(engine);
            });
            Assert.True(player.Parted == null, player.Parted?.ToString());
            Assert.Equal(Rows(recording.Checkpoints), Rows(player.Checkpoints));
            again = Final(engine);
            Movie.Release();
        });
        Assert.Equal(recorded, again);
        Assert.Equal(fought.Record.Ticks, played!.Record.Ticks);
    }

    // ---------------------------------------------------------------- helpers

    // The first two minutes press confirm and now and then start; then the fuzzer mashes the pad
    private static ActionFrame Actions(int frame, KeyFuzzer fuzzer)
    {
        if (frame < 60 * 120)
        {
            if (frame % 97 == 0) return ActionFrame.Press(GameAction.Menu);
            return frame % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None;
        }
        return fuzzer.Next();
    }

    private static (string Final, List<MovieCheckpoint> Rows) PlayBack(InputRecording recording, string folder)
    {
        var player = new MoviePlayer(recording);
        var engine = player.Prepare(folder);
        player.PlayToEnd(engine);
        Assert.True(player.Parted == null, player.Parted?.ToString());
        Assert.True(player.Done);
        string final = Final(engine);
        Movie.Release();
        return (final, player.Checkpoints);
    }

    private static List<string> Rows(IEnumerable<MovieCheckpoint> rows) => rows.Select(r => $"{r.Frame}: {string.Join(",", r.Hash)}").ToList();

    // What a game came to: the hash's row and, once a game is under way, the save it would write (with the frame's
    // clock still held, as the save names the time it was written)
    private static string Final(GameEngine engine)
    {
        var flow = engine.Drive.Flow;
        string row = string.Join(",", StateHash.Of(flow));
        string save;
        try
        {
            save = flow.State != GameState.Title && flow.Map != null && flow.Player != null ? SaveManager.Write(engine.Drive.BuildSave()) : "(at the title)";
        }
        catch (Exception e)
        {
            save = $"(no save: {e.GetType().Name})";
        }
        return $"{flow.State} {row}\n{save}";
    }

    // A folder of its own for the saves, and everything a game puts in force put back afterwards
    private static void Sandbox(Action<string> run)
    {
        string folder = Path.Combine(Path.GetTempPath(), "recording-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        var heard = AudioManager.Listen();
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            run(folder);
        }
        finally
        {
            Movie.Release();
            AudioManager.StopListening();
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            PlayerIdentity.InRegion(RegionDatabase.First);
            InputManager.Reset();
            Text.Use("en");
            GameClock.Fixed = null;
            GameClock.FixedSeason = null;
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }
}
