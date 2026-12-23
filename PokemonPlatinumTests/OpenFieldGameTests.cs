using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 32 · OW1 in the whole game with no window: the player put in an empty open map stands there while the field's
/// clock runs two ticks a frame; the place is saved to the millimetre and a continued game wakes there, or on its grid
/// place where the game knows no open map of that name; the hash of what decides play moves with the open place and
/// its ticks and is the grid's own where no open map is in force; and a recording of ten seconds in an empty open map,
/// begun at the title with the save in its slot, plays back twice to the same hashes and save. With
/// <c>WRITE_SAVE_FIXTURES=&lt;folder&gt;</c> it also writes today's save in an open map for the corpus.
/// It seeds the dice and holds the clock, so it runs with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class OpenFieldGameTests
{
    private const float Frame = 1f / 60f;
    private static readonly DateTime Start = new(2026, 6, 1, 9, 30, 0, DateTimeKind.Utc);

    /// <summary>An open test region's map with nothing in it but a marker to stand on (OW2 gives the open test world its ground).</summary>
    private static OpenMap EmptyMap() =>
        new("OpenTestField", "OpenTest", new[] { new OpenMarker("start", new OpenPos(12_345, 2_500, -6_789), OpenYaw.East + 100) });

    private static void Run(GameEngine engine, int frames)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(ActionFrame.None);
            engine.Update(Frame);
        }
        InputManager.Feed(null);
    }

    [Fact]
    public void ThePlayerInAnOpenMapStandsWhileTheClockRunsAndIsSavedToTheMillimetre()
    {
        // (a day with no festival on it: from 18 December to 2 January the first frame's clock sets midwinter's flag, plan 40 · GE9)
        var date = GameClock.FixedDate;
        GameClock.FixedDate = Start.Date;
        try { StandInAnOpenMap(); }
        finally { GameClock.FixedDate = date; }
    }

    private static void StandInAnOpenMap()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var gridRow = StateHash.Of(game.Flow);
            Assert.Null(game.OpenField);
            Assert.False(engine.InOpenField);
            Assert.Equal(FieldKind.Grid, engine.FieldHere);

            var map = EmptyMap();
            game.PlaceOpen(map, "start");
            Assert.True(engine.InOpenField);
            Assert.Same(map, game.OpenMap);
            Assert.Equal(new OpenPos(12_345, 2_500, -6_789), game.OpenPlayer!.Pos);
            // The grid's place is kept beside it, where the player last stood on the grid
            Assert.Equal(("Sinnoh", 116, 886), (game.Map.Name, game.Player.GridX, game.Player.GridY));

            // In an open map the place in the hash is the open one
            var entered = StateHash.Of(game.Flow);
            Assert.Equal(new[] { "place" }, StateHash.Parted(gridRow, entered));

            // Three seconds: 360 ticks, and the player stands where they were put (a map with no ground is a place to stand, OW3)
            int steps = game.Pastimes.Steps;
            Run(engine, 180);
            Assert.Equal(360, game.OpenField!.Clock.Tick);
            Assert.Equal(new OpenPos(12_345, 2_500, -6_789), game.OpenPlayer!.Pos);
            Assert.Equal(steps, game.Pastimes.Steps);
            Assert.Equal(GameState.Overworld, game.State);
            Assert.Equal(new[] { "place" }, StateHash.Parted(entered, StateHash.Of(game.Flow)));

            // Saved: the open place to the millimetre, the grid's place beside it
            var save = game.BuildSave();
            Assert.Equal(SaveData.CurrentSave, save.SaveVersion);
            Assert.Equal(new OpenPlace("OpenTestField", new OpenPos(12_345, 2_500, -6_789), OpenYaw.East + 100), save.OpenPlace!.ToPlace());
            Assert.Equal(("Sinnoh", 116, 886), (save.CurrentMapName, save.PlayerGridX, save.PlayerGridY));
            Assert.True(game.Save());
            Assert.Equal(save.OpenPlace.ToPlace(), SaveManager.Read(File.ReadAllText(game.SaveFile))!.OpenPlace!.ToPlace());

            // Continued, with the open map known: the player wakes in it, its clock begun afresh
            game.Place(MapDatabase.Get("Sinnoh"), 120, 880, Direction.Up);
            Assert.Null(game.OpenField);
            Assert.NotEqual(gridRow[1], StateHash.Of(game.Flow)[1]);
            engine.ContinueGame();
            Assert.True(engine.InOpenField);
            Assert.Equal(save.OpenPlace!.ToPlace(), game.OpenField!.Place);
            Assert.Equal(0, game.OpenField.Clock.Tick);
            Assert.Equal(("Sinnoh", 116, 886), (game.Map.Name, game.Player.GridX, game.Player.GridY));

            // Placed back on the grid, the hash's place is the grid's own again, to the bit
            game.Place(MapDatabase.Get("Sinnoh"), 116, 886, Direction.Down);
            Assert.Equal(gridRow[1], StateHash.Of(game.Flow)[1]);
        });
    }

    [Fact]
    public void ASaveInAnOpenMapTheGameDoesntKnowWakesOnItsGridPlace()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            game.PlaceOpen(EmptyMap(), "start");
            string written = SaveManager.Write(game.BuildSave());

            // Another game, with no open map: the save wakes where it last stood on the grid
            Headless.Play(other =>
            {
                File.WriteAllText(other.Drive.SaveFile, written);
                other.ContinueGame();
                Assert.False(other.InOpenField);
                Assert.Equal(("Sinnoh", 116, 886), (other.Drive.Map.Name, other.Drive.Player.GridX, other.Drive.Player.GridY));
                // and its next save stands on the grid
                Assert.Null(other.Drive.BuildSave().OpenPlace);
            });
        });
    }

    [Fact]
    public void AnOpenMapMayNotTakeAGridMapsName()
    {
        Headless.Play(engine =>
        {
            Assert.Throws<ArgumentException>(() => engine.Drive.AddOpenMap(new OpenMap("Sinnoh", "OpenTest")));
            Assert.Throws<ArgumentException>(() => engine.Drive.PlaceOpen(EmptyMap(), "nowhere"));
        });
    }

    [Fact]
    public void TodaysSaveInAnOpenMapForTheCorpusIsTheEnginesOwn()
    {
        string? folder = Environment.GetEnvironmentVariable("WRITE_SAVE_FIXTURES");
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            Run(engine, 2);
            game.PlaceOpen(EmptyMap(), "start");
            Run(engine, 2);
            var save = game.BuildSave();
            Assert.NotNull(save.OpenPlace);
            if (folder != null)
            {
                Directory.CreateDirectory(folder);
                string prefix = $"w{SaveData.CurrentWorld}-s{StoryState.CurrentVersion}-v{SaveData.CurrentSave}-";
                File.WriteAllText(Path.Combine(folder, prefix + "in-an-open-map.json"), SaveManager.Write(save));
            }
        });
    }

    [Fact]
    public void TenSecondsRecordedInAnEmptyOpenMapPlayBackTheSameTwice()
    {
        InputRecording? recording = null;
        string recorded = "", first = "", second = "";
        List<MovieCheckpoint>? firstRows = null, secondRows = null;
        long ticksRecorded = 0;

        Sandbox(folder =>
        {
            // The save in slot 1: a game past the opening, stood in the empty open map
            string written = "";
            Headless.Play(engine =>
            {
                Headless.PastTheOpening(engine);
                engine.Drive.PlaceOpen(EmptyMap(), "start");
                written = SaveManager.Write(engine.Drive.BuildSave());
            });
            File.WriteAllText(SavePaths.Current.Slot(1), written);

            // Recorded: the title, CONTINUE on the slot's card, then the open field
            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 321, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh" };
            engine.InitializeHeadless();
            engine.Drive.AddOpenMap(EmptyMap());
            int inField = -1;
            var source = new ListInput(f =>
            {
                if (inField < 0 && engine.InOpenField && engine.Drive.State == GameState.Overworld) inField = f;
                if (inField >= 0 && f >= inField + 60 * 10) return null;
                if (f >= 60 * 60) return null;
                return inField < 0 && f % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None;
            }, Start);
            while (source.Next(Frame) is { } frame) recorder.Step(engine, frame);
            Assert.True(inField >= 0, $"the game never came into the open map: {engine.Drive.State}, on {engine.Drive.Map?.Name}");
            ticksRecorded = engine.Drive.OpenField!.Clock.Tick;
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.NotNull(recording);
        Assert.InRange(ticksRecorded, 120 * 10 - 2, 120 * 10 + 4);
        Assert.Contains("\"OpenPlace\"", recorded);

        using (var stream = new MemoryStream())
        {
            recording!.Write(stream);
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

    /// <summary>A frame of the stick at a tilt, the run button held or not (plan 32 · OW3).</summary>
    private static ActionFrame Stick(sbyte x, sbyte y, bool run = false)
    {
        var f = ActionFrame.Stick(x, y);
        var r = ActionFrame.Press(GameAction.Run);
        return run ? new ActionFrame(f.Down | r.Down, f.Pressed | r.Pressed) { MoveX = x, MoveY = y } : f;
    }

    private static void RunStick(GameEngine engine, int frames, sbyte x, sbyte y, bool run = false)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(Stick(x, y, run));
            engine.Update(Frame);
        }
        InputManager.Feed(null);
    }

    [Fact]
    public void ThePlayerWalksTheOpenTestWorldByTheStickAndIsSavedAndContinuedToTheMillimetre()
    {
        // Plan 32 · OW3: the open test world's baked level 0 as the game's map, the player on its west road
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var map = OpenWorldCapsuleTests.LabMap();
            game.PlaceOpen(map, "west_road");
            var start = game.OpenPlayer!.Pos;

            // Two seconds east at a full tilt: three metres, facing east
            RunStick(engine, 120, 127, 0);
            var walked = game.OpenPlayer!.Pos;
            Assert.InRange(Math.Sqrt(walked.GroundDistanceSquared(start)), 2_990, 3_010);
            Assert.Equal(OpenYaw.East, game.OpenPlayer.Yaw);
            Assert.Equal(OpenStance.Standing, game.OpenPlayer.Body.Stance);
            // Two running south: nine metres
            RunStick(engine, 120, 0, 127, run: true);
            var ran = game.OpenPlayer!.Pos;
            Assert.InRange(ran.Z - walked.Z, 8_950, 9_010);
            Assert.Equal(OpenYaw.South, game.OpenPlayer.Yaw);
            // On the meadow's ground, not hanging in the air
            Assert.InRange(ran.Y - (int)Math.Round(map.Ground.Footing(ran.MetresX, ran.MetresZ, 30, -30)!.Value.Y * 1000), -1, 1);
            // Half a tilt walks at half the pace
            var before = game.OpenPlayer.Pos;
            RunStick(engine, 120, -64, 0);
            Assert.InRange(before.X - game.OpenPlayer.Pos.X, 1_490, 1_530);

            // Saved: where the capsule stands, to the millimetre
            var save = game.BuildSave();
            var stood = game.OpenField!.Place;
            Assert.Equal(stood, save.OpenPlace!.ToPlace());
            Assert.True(game.Save());

            // Continued: the player wakes on that millimetre, and walks on from it
            game.Place(MapDatabase.Get("Sinnoh"), 120, 880, Direction.Up);
            engine.ContinueGame();
            Assert.True(engine.InOpenField);
            Assert.Equal(stood, game.OpenField!.Place);
            // The stick at rest through CONTINUE's fade: the capsule stands where it woke, settled on the ground
            Run(engine, 60);
            Assert.Equal(stood, game.OpenField!.Place);
            RunStick(engine, 60, 0, -127);
            Assert.InRange(stood.Pos.Z - game.OpenPlayer!.Pos.Z, 1_490, 1_510);
            Assert.Equal(OpenYaw.North, game.OpenPlayer.Yaw);
        });
    }

    [Fact]
    public void TheRulesSteerByTheWorldWhateverTheCameraLooksAt()
    {
        // Plan 32's decision 17: the stick is turned by the camera where the game's window reads it, so a frame the
        // engine is handed is in the world's ways: a camera turned to look west changes nothing of a walk east
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            game.PlaceOpen(OpenWorldCapsuleTests.LabMap(), "west_road");
            game.OpenCamera.Face(System.Math.PI * 1.5);
            var start = game.OpenPlayer!.Pos;
            RunStick(engine, 120, 127, 0);
            Assert.InRange(game.OpenPlayer!.Pos.X - start.X, 2_990, 3_010);
            Assert.Equal(OpenYaw.East, game.OpenPlayer.Yaw);
            // and a tool's engine hands its frames on as they come: it has no camera to steer by
            Assert.Null(engine.OpenStickYaw);
        });
    }

    [Fact]
    public void TheGamesWindowTurnsTheStickByTheCameraAndLeavesTheCameraWhereItIsTurned()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            // On the grid nothing is turned
            engine.SteersByTheCamera = true;
            Assert.Null(engine.OpenStickYaw);
            game.PlaceOpen(OpenWorldCapsuleTests.LabMap(), "west_road");
            game.OpenCamera.Face(System.Math.PI / 2);
            Assert.Equal(System.Math.PI / 2, engine.OpenStickYaw!.Value, 9);

            // Up at a camera looking east walks east, as the window's frames are turned before the engine has them
            var start = game.OpenPlayer!.Pos;
            for (int f = 0; f < 120; f++) Window(engine, ActionFrame.Stick(0, -127));
            Assert.InRange(game.OpenPlayer!.Pos.X - start.X, 2_980, 3_010);
            Assert.InRange(System.Math.Abs(game.OpenPlayer.Pos.Z - start.Z), 0, 20);

            // Right, held five seconds, walks south and the camera stays where it was turned: a camera that eased round
            // behind the walker would turn the way right goes with it, and a walk to the side would run in circles
            double yaw = game.OpenCamera.Yaw;
            var before = game.OpenPlayer.Pos;
            for (int f = 0; f < 300; f++) Window(engine, ActionFrame.Stick(127, 0));
            Assert.Equal(yaw, game.OpenCamera.Yaw, 9);
            Assert.InRange(game.OpenPlayer.Pos.Z - before.Z, 7_000, 7_600);
            Assert.InRange(System.Math.Abs(game.OpenPlayer.Pos.X - before.X), 0, 40);

            // The start menu's cursor keeps the keys: the menu open, nothing is turned
            Window(engine, ActionFrame.Press(GameAction.Menu));
            Assert.True(game.StartMenu.IsActive);
            Assert.Null(engine.OpenStickYaw);
        });
        InputManager.Feed(null);
    }

    /// <summary>A frame as the game's own window hands it on: turned by the camera's way as it was read (plan 32's decision 17).</summary>
    private static void Window(GameEngine engine, ActionFrame read)
    {
        InputManager.Feed(CameraSteering.Turn(read, engine.OpenStickYaw));
        engine.Update(Frame);
    }

    [Fact]
    public void TenSecondsWalkedByTheCameraRecordedPlayBackTheSameTwice()
    {
        // Plan 32's decision 17: a recording made as the game's window makes it, the stick turned by the camera as it is
        // read and the camera turned by the shoulder now and then, holds the stick in the world's ways, so an engine with
        // no camera to steer by (a replay's) plays it back to the same hashes and save
        InputRecording? recording = null;
        string recorded = "", first = "", second = "";
        List<MovieCheckpoint>? firstRows = null, secondRows = null;
        OpenPos startedAt = default, endedAt = default;
        bool turnedTheStick = false;

        Sandbox(folder =>
        {
            string written = "";
            Headless.Play(engine =>
            {
                Headless.PastTheOpening(engine);
                engine.Drive.PlaceOpen(OpenWorldCapsuleTests.LabMap(), "west_road");
                startedAt = engine.Drive.OpenPlayer!.Pos;
                written = SaveManager.Write(engine.Drive.BuildSave());
            });
            File.WriteAllText(SavePaths.Current.Slot(1), written);

            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 655, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh", SteersByTheCamera = true };
            engine.InitializeHeadless();
            engine.Drive.AddOpenMap(OpenWorldCapsuleTests.LabMap());
            int inField = -1;
            var source = new ListInput(f =>
            {
                if (inField < 0 && engine.InOpenField && engine.Drive.State == GameState.Overworld) inField = f;
                if (inField >= 0 && f >= inField + 60 * 10) return null;
                if (f >= 60 * 60) return null;
                if (inField < 0) return f % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None;
                int k = (f - inField) / 75;
                double angle = 0.3 + k % 4 * 0.5;
                var stick = Stick((sbyte)Math.Round(Math.Cos(angle) * 127), (sbyte)Math.Round(-Math.Abs(Math.Sin(angle)) * 127), run: k % 3 == 1);
                // The camera turned to the right by the shoulder for a moment of every other stretch
                bool turning = k % 2 == 1 && (f - inField) % 75 < 30;
                return turning ? new ActionFrame(stick.Down | ActionFrame.Press(GameAction.PageRight).Down, stick.Pressed) { MoveX = stick.MoveX, MoveY = stick.MoveY } : stick;
            }, Start);
            while (source.Next(Frame) is { } frame)
            {
                // Turned as the window's frames are, before the recorder keeps them
                var turned = CameraSteering.Turn(frame, engine.OpenStickYaw);
                if (turned.Actions.MoveX != frame.Actions.MoveX || turned.Actions.MoveY != frame.Actions.MoveY) turnedTheStick = true;
                recorder.Step(engine, turned);
            }
            Assert.True(inField >= 0, $"the game never came into the open map: {engine.Drive.State}");
            endedAt = engine.Drive.OpenPlayer!.Pos;
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.NotNull(recording);
        Assert.True(turnedTheStick, "the camera never turned the stick");
        Assert.True(Math.Sqrt(endedAt.GroundDistanceSquared(startedAt)) > 3_000, $"{startedAt} to {endedAt}");

        using (var stream = new MemoryStream())
        {
            recording!.Write(stream);
            stream.Position = 0;
            recording = InputRecording.Read(stream);
        }

        Sandbox(folder => (first, firstRows) = PlayBack(recording, folder, () => OpenWorldCapsuleTests.LabMap()));
        Sandbox(folder => (second, secondRows) = PlayBack(recording, folder, () => OpenWorldCapsuleTests.LabMap()));

        Assert.Equal(recorded, first);
        Assert.Equal(recorded, second);
        Assert.Equal(Rows(recording.Checkpoints), Rows(firstRows!));
        Assert.Equal(Rows(recording.Checkpoints), Rows(secondRows!));
    }

    [Fact]
    public void TenSecondsWalkedInTheOpenTestWorldRecordedPlayBackTheSameTwice()
    {
        // Plan 32 · OW3: as the empty map's recording, but walking: the stick swung round eight ways, the run button
        // now held and now not, east and south-east over the open test world's meadow
        InputRecording? recording = null;
        string recorded = "", first = "", second = "";
        List<MovieCheckpoint>? firstRows = null, secondRows = null;
        OpenPos startedAt = default, endedAt = default;

        Sandbox(folder =>
        {
            string written = "";
            Headless.Play(engine =>
            {
                Headless.PastTheOpening(engine);
                engine.Drive.PlaceOpen(OpenWorldCapsuleTests.LabMap(), "west_road");
                startedAt = engine.Drive.OpenPlayer!.Pos;
                written = SaveManager.Write(engine.Drive.BuildSave());
            });
            File.WriteAllText(SavePaths.Current.Slot(1), written);

            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 654, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh" };
            engine.InitializeHeadless();
            engine.Drive.AddOpenMap(OpenWorldCapsuleTests.LabMap());
            int inField = -1;
            var source = new ListInput(f =>
            {
                if (inField < 0 && engine.InOpenField && engine.Drive.State == GameState.Overworld) inField = f;
                if (inField >= 0 && f >= inField + 60 * 10) return null;
                if (f >= 60 * 60) return null;
                if (inField < 0) return f % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None;
                int k = (f - inField) / 75;
                double angle = 0.3 + k % 4 * 0.5;
                return Stick((sbyte)Math.Round(Math.Cos(angle) * 127), (sbyte)Math.Round(Math.Sin(angle) * 127), run: k % 3 == 1);
            }, Start);
            while (source.Next(Frame) is { } frame) recorder.Step(engine, frame);
            Assert.True(inField >= 0, $"the game never came into the open map: {engine.Drive.State}");
            endedAt = engine.Drive.OpenPlayer!.Pos;
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.NotNull(recording);
        Assert.True(Math.Sqrt(endedAt.GroundDistanceSquared(startedAt)) > 3_000, $"{startedAt} to {endedAt}");

        using (var stream = new MemoryStream())
        {
            recording!.Write(stream);
            stream.Position = 0;
            recording = InputRecording.Read(stream);
        }

        Sandbox(folder => (first, firstRows) = PlayBack(recording, folder, () => OpenWorldCapsuleTests.LabMap()));
        Sandbox(folder => (second, secondRows) = PlayBack(recording, folder, () => OpenWorldCapsuleTests.LabMap()));

        Assert.Equal(recorded, first);
        Assert.Equal(recorded, second);
        Assert.Equal(Rows(recording.Checkpoints), Rows(firstRows!));
        Assert.Equal(Rows(recording.Checkpoints), Rows(secondRows!));
    }

    [Fact]
    public void AWalkAmongTheOpenTestWorldsPeopleAndWildPokemonRecordedPlaysBackTheSameTwice()
    {
        // Plan 32 · OW10: as above, on the lab with its places, people, zones and navigation mesh: from the tunnel's east
        // mouth south into the south meadow's zone and about it, while its wild Pokémon come out round the player and wander
        // (OW7) with the meadow's people about (OW6), and the hash keeps both every second
        InputRecording? recording = null;
        string recorded = "", first = "", second = "";
        List<MovieCheckpoint>? firstRows = null, secondRows = null;
        int mostWild = 0;

        Sandbox(folder =>
        {
            string written = "";
            Headless.Play(engine =>
            {
                Headless.PastTheOpening(engine);
                engine.Drive.PlaceOpen(OpenWorldPeopleTests.LabWithPeople(), "east_mouth");
                written = SaveManager.Write(engine.Drive.BuildSave());
            });
            File.WriteAllText(SavePaths.Current.Slot(1), written);

            var settings = new GameSettings { Muted = true };
            var recorder = MovieRecorder.Begin(settings, folder, "Sinnoh", seed: 987, fixFrameClock: true);
            var engine = new GameEngine(settings) { NewGameRegion = "Sinnoh" };
            engine.InitializeHeadless();
            engine.Drive.AddOpenMap(OpenWorldPeopleTests.LabWithPeople());
            int inField = -1;
            var source = new ListInput(f =>
            {
                if (inField < 0 && engine.InOpenField && engine.Drive.State == GameState.Overworld) inField = f;
                if (inField >= 0 && f >= inField + 60 * 15) return null;
                if (f >= 60 * 60) return null;
                if (inField < 0) return f % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None;
                if (engine.Drive.OpenWild is { } wild) mostWild = Math.Max(mostWild, wild.All.Count);
                // In a battle or under a line, the confirm button; in the field, south-west into the zone and about it
                if (engine.Drive.State != GameState.Overworld || engine.ScriptRunning) return f % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None;
                int k = (f - inField) / 90;
                double angle = Math.PI * 0.62 + k % 5 * 0.7;
                return Stick((sbyte)Math.Round(Math.Cos(angle) * 127), (sbyte)Math.Round(Math.Sin(angle) * 127), run: k % 2 == 0);
            }, Start);
            while (source.Next(Frame) is { } frame) recorder.Step(engine, frame);
            Assert.True(inField >= 0, $"the game never came into the open map: {engine.Drive.State}");
            recorded = Final(engine);
            recording = recorder.Recording;
            Movie.Release();
        });
        Assert.NotNull(recording);
        Assert.True(mostWild > 0, "no wild Pokémon came out while the walk was recorded");

        using (var stream = new MemoryStream())
        {
            recording!.Write(stream);
            stream.Position = 0;
            recording = InputRecording.Read(stream);
        }

        Sandbox(folder => (first, firstRows) = PlayBack(recording, folder, OpenWorldPeopleTests.LabWithPeople));
        Sandbox(folder => (second, secondRows) = PlayBack(recording, folder, OpenWorldPeopleTests.LabWithPeople));

        Assert.Equal(recorded, first);
        Assert.Equal(recorded, second);
        Assert.Equal(Rows(recording.Checkpoints), Rows(firstRows!));
        Assert.Equal(Rows(recording.Checkpoints), Rows(secondRows!));
    }

    // ---------------------------------------------------------------- helpers (as RecordingTests')

    private static (string Final, List<MovieCheckpoint> Rows) PlayBack(InputRecording recording, string folder, Func<OpenMap>? map = null)
    {
        var player = new MoviePlayer(recording);
        var engine = player.Prepare(folder);
        engine.Drive.AddOpenMap((map ?? EmptyMap)());
        player.PlayToEnd(engine);
        Assert.True(player.Parted == null, player.Parted?.ToString());
        Assert.True(player.Done);
        Assert.True(engine.InOpenField);
        string final = Final(engine);
        Movie.Release();
        return (final, player.Checkpoints);
    }

    private static List<string> Rows(IEnumerable<MovieCheckpoint> rows) => rows.Select(r => $"{r.Frame}: {string.Join(",", r.Hash)}").ToList();

    private static string Final(GameEngine engine)
    {
        var flow = engine.Drive.Flow;
        return $"{flow.State} {string.Join(",", StateHash.Of(flow))}\n{SaveManager.Write(engine.Drive.BuildSave())}";
    }

    private static void Sandbox(Action<string> run)
    {
        string folder = Path.Combine(Path.GetTempPath(), "openrec-" + Guid.NewGuid().ToString("N"));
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
