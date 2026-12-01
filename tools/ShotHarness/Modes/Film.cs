using System.Collections.Concurrent;
using System.Diagnostics;

// Films: every frame of a stretch of a scenario written out, for a trailer or a clip (the scenarios' verbs `film`,
// `scene` and `watch`; Core/ShotScenario.cs reads them).
//
//   film start <name> [fps] [4k]   from the next frame on, every frame the scenario draws is written to
//                                  <out dir>/<scenario>/<name>/f000000.png (60 a second unless fps says 30, 20,
//                                  15 or 12; 1920×1080 unless 4k)
//   film stop                      ends it, and makes <name>.mp4 beside the frames with ffmpeg when ffmpeg is on the
//                                  PATH (or FFMPEG names it); otherwise prints the command that would
//   scene <file> [place]           a script file (beside the scenario) started over the field, then `watch`ed: its first
//                                  script runs, its names meaning the people of the place (the area the player stands
//                                  in, or the map's name, unless named)
//   watch [seconds]                the game played on as a player watches it: each line of text left on the screen a
//                                  while once it is written, a battle's lines the same, until no script runs and nothing
//                                  is said (or a question is asked, a battle reaches its menu, or the seconds are up)
//
// The game's clock is the harness's own, so a film is the same every run and never drops a frame however slowly the
// frames are written. The game is muted: its music is made apart with tools/MusicRender.

partial class Harness
{
    // The film being made, or null
    Film? film;

    sealed class Film
    {
        public required string Name;
        public required string Folder;
        public required int Every;          // a frame written every so many of the game's (60 a second)
        public required bool Full;           // 3840×2160, else halved
        public int Counted;                  // the game's frames since it began
        public int Written;                  // frames written
        public readonly BlockingCollection<(Image Img, string Path)> Queue = new(boundedCapacity: 48);
        public readonly List<Thread> Writers = new();
        public int Fps => 60 / Every;
        // Each line of text shown while filming and the second it appeared, for its voice
        public readonly List<(double Seconds, string Text)> Lines = new();
        public string? Showing;
    }

    /// <summary>Whether frames drawn now are written: the harness then draws every frame, never one in six.</summary>
    bool Filming => film != null;

    /// <summary>The frame just drawn, written if a film is being made (called after every engine.Draw of Frames and Skip).</summary>
    void FilmFrame()
    {
        var f = film;
        if (f == null) return;
        // The line on the screen, noted the frame it first shows (a battle's message or the field's text box)
        string? showing = game.State == GameState.Battle && game.Battle is { } b ? b.CurrentMessage
            : game.Dialogue.IsActive ? game.Dialogue.CurrentLine : null;
        if (showing != f.Showing)
        {
            f.Showing = showing;
            if (!string.IsNullOrWhiteSpace(showing)) f.Lines.Add((f.Counted / 60.0, showing));
        }
        if (f.Counted++ % f.Every != 0) return;
        var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
        Raylib.ImageFlipVertical(ref img);
        if (!f.Full) Raylib.ImageResize(ref img, img.Width / GameEngine.RenderScale, img.Height / GameEngine.RenderScale);
        f.Queue.Add((img, Path.Combine(f.Folder, $"f{f.Written++:000000}.png")));
    }

    string? FilmCommand(ShotScenario scenario, IReadOnlyList<string> a, string folder, Action<string> say)
    {
        if (a[0] == "stop")
        {
            if (film == null) return "no film is being made";
            EndFilm(say);
            return null;
        }
        if (film != null) return $"the film {film.Name} is still being made (film stop first)";
        string name = a[1];
        int fps = a.Skip(2).Where(w => w != "4k").Select(int.Parse).DefaultIfEmpty(60).First();
        var f = new Film { Name = name, Folder = Path.Combine(folder, name), Every = 60 / fps, Full = a.Contains("4k") };
        if (Directory.Exists(f.Folder)) Directory.Delete(f.Folder, recursive: true);
        Directory.CreateDirectory(f.Folder);
        // Writing a PNG takes longer than drawing a frame: four writers keep up with it
        for (int i = 0; i < 4; i++)
        {
            var writer = new Thread(() =>
            {
                foreach (var (img, path) in f.Queue.GetConsumingEnumerable())
                {
                    Raylib.ExportImage(img, path);
                    Raylib.UnloadImage(img);
                }
            }) { IsBackground = true, Name = "film writer" };
            writer.Start();
            f.Writers.Add(writer);
        }
        film = f;
        say($"  filming {name}: {fps} frames a second, {(f.Full ? "3840×2160" : "1920×1080")}, into {f.Folder}");
        return null;
    }

    void EndFilm(Action<string> say)
    {
        var f = film!;
        film = null;
        f.Queue.CompleteAdding();
        foreach (var writer in f.Writers) writer.Join();
        say($"  film {f.Name}: {f.Written} frames, {f.Written / (double)f.Fps:0.00} s");
        string mp4 = Path.Combine(Path.GetDirectoryName(f.Folder)!, f.Name + ".mp4");
        double length = f.Written / (double)f.Fps;
        // The voices: each line shown that has a take in the voice pack, laid under the picture from the moment it
        // appeared, over a silent track as long as the film (so every film has sound and the trailer's clips join)
        var takes = VoicesOf(f, say);
        var inputs = new System.Text.StringBuilder($"-y -framerate {f.Fps} -i \"{Path.Combine(f.Folder, "f%06d.png")}\"");
        inputs.Append($" -f lavfi -t {length.ToString(System.Globalization.CultureInfo.InvariantCulture)} -i anullsrc=r=48000:cl=stereo");
        var graph = new System.Text.StringBuilder();
        for (int i = 0; i < takes.Count; i++)
        {
            inputs.Append($" -i \"{takes[i].File}\"");
            graph.Append($"[{i + 2}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={(int)Math.Round(takes[i].Seconds * 1000)}:all=1[v{i}];");
        }
        graph.Append("[1:a]");
        for (int i = 0; i < takes.Count; i++) graph.Append($"[v{i}]");
        graph.Append($"amix=inputs={takes.Count + 1}:duration=first:normalize=0[a]");
        string arguments = $"{inputs} -filter_complex \"{graph}\" -map 0:v -map \"[a]\" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k \"{mp4}\"";
        string? ffmpeg = FindFfmpeg();
        if (ffmpeg == null)
        {
            say($"  no ffmpeg on the PATH (or FFMPEG): make the video with");
            say($"    ffmpeg {arguments}");
            File.WriteAllText(Path.Combine(f.Folder, "make-video.txt"), "ffmpeg " + arguments + Environment.NewLine);
            return;
        }
        var run = Process.Start(new ProcessStartInfo(ffmpeg, arguments) { RedirectStandardError = true, UseShellExecute = false })!;
        string log = run.StandardError.ReadToEnd();
        run.WaitForExit();
        if (run.ExitCode == 0) say($"  wrote {mp4}");
        else say($"  !! ffmpeg ended with {run.ExitCode}: {log.Split('\n').LastOrDefault(l => l.Trim().Length > 0)}");
    }

    // The voice catalogue's spoken lines by their English (Data/voice/lines.json) and the pack's folder (voice/<language>,
    // FILM_VOICES or the repository's): found once, from the harness's own folder up
    static Dictionary<string, (string Voice, string Key)>? voiceLines;
    static string? voiceFolder;

    List<(double Seconds, string File)> VoicesOf(Film f, Action<string> say)
    {
        var found = new List<(double, string)>();
        if (voiceLines == null)
        {
            voiceLines = new();
            string? root = null;
            for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir != null && root == null; dir = dir.Parent)
                if (File.Exists(Path.Combine(dir.FullName, "PokemonPlatinum.sln"))) root = dir.FullName;
            string language = Environment.GetEnvironmentVariable("FILM_LANGUAGE") is { Length: > 0 } l ? l : "en";
            voiceFolder = Environment.GetEnvironmentVariable("FILM_VOICES") is { Length: > 0 } v ? v
                : root != null ? Path.Combine(root, "voice", language) : null;
            string catalogue = root != null ? Path.Combine(root, "PokemonPlatinumEngine", "Data", "voice", "lines.json") : "";
            if (File.Exists(catalogue))
            {
                using var doc = System.Text.Json.JsonDocument.Parse(File.ReadAllText(catalogue));
                foreach (var line in doc.RootElement.GetProperty("lines").EnumerateArray())
                {
                    string en = line.GetProperty("en").GetString() ?? "";
                    if (en.Length > 0 && !voiceLines.ContainsKey(en))
                        voiceLines[en] = (line.GetProperty("voice").GetString() ?? "", line.GetProperty("key").GetString() ?? "");
                }
            }
        }
        var log = new List<string>();
        foreach (var (seconds, text) in f.Lines)
        {
            string? take = null;
            if (voiceFolder != null && voiceLines.TryGetValue(text, out var line))
                foreach (string ext in new[] { ".ogg", ".wav" })
                {
                    string path = Path.Combine(voiceFolder, line.Voice, line.Key.Replace(':', '+') + ext);
                    if (File.Exists(path)) { take = path; break; }
                }
            if (take != null) found.Add((seconds, take));
            log.Add($"{seconds,7:0.00}  {(take != null ? Path.GetFileName(take) : "(no take)")}  {text}");
        }
        File.WriteAllLines(Path.Combine(f.Folder, "lines.txt"), log);
        say($"  {f.Lines.Count} line(s) shown, {found.Count} voiced (lines.txt)");
        return found;
    }

    static string? FindFfmpeg()
    {
        if (Environment.GetEnvironmentVariable("FFMPEG") is { Length: > 0 } named && File.Exists(named)) return named;
        string exe = OperatingSystem.IsWindows() ? "ffmpeg.exe" : "ffmpeg";
        foreach (string dir in (Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator))
        {
            if (dir.Length == 0) continue;
            string path = Path.Combine(dir.Trim('"'), exe);
            if (File.Exists(path)) return path;
        }
        return null;
    }

    // `scene <file> [place]`: a script file of the scenario's started over the field, then watched
    string? SceneCommand(ShotScenario scenario, IReadOnlyList<string> a, Action<string> say)
    {
        string path = Path.GetFullPath(a[0], Path.GetDirectoryName(Path.GetFullPath(scenario.File))!);
        if (!File.Exists(path)) path = Path.GetFullPath(a[0], startDir);
        if (!File.Exists(path)) return $"no script file at {a[0]}";
        if (game.State != GameState.Overworld || game.ScriptRunning) return "the field isn't free for a scene";
        var p = game.Player;
        string place = a.Count > 1 ? a[1] : game.Map.AreaAt(p.GridX, p.GridY)?.Key ?? game.Map.Name;
        var scripts = ScriptParser.Parse(place, File.ReadAllText(path));
        if (scripts.Count == 0) return $"{a[0]} holds no script";
        say($"  the scene {scripts[0].Name} of {Path.GetFileName(path)}, its names meaning {place}'s people");
        engine.StartScript(scripts[0]);
        Frames(1);
        return Watch(600, say);
    }

    // `watch [seconds]`: the game played on as a player watches it
    string? Watch(double seconds, Action<string> say)
    {
        int most = (int)Math.Round(seconds * 60.0);
        float held = 0f;
        string? lastLine = null;
        for (int i = 0; i < most; i++)
        {
            if (game.Choice.IsOpen) { say("  a question: " + string.Join(" | ", game.Choice.Options)); return null; }
            if (game.State == GameState.Battle && game.Battle is { } b)
            {
                if (b.IsBattleOver) { FieldAgain(); Frames(1); continue; }
                if (b.HUD.MenuState == BattleMenuState.Main) { say("  the battle at its menu"); return null; }
                if (b.IsWaitingForConfirm)
                {
                    if (b.CurrentMessage != lastLine) { lastLine = b.CurrentMessage; held = 0f; say("  " + lastLine); }
                    if ((held += 1f / 60f) >= HoldFor(lastLine)) { Confirm(b); held = 0f; continue; }
                }
                Frames(1);
                continue;
            }
            if (game.State == GameState.Evolution) { FieldAgain(); Frames(1); continue; }
            var box = game.Dialogue;
            if (box.IsActive)
            {
                if (box.IsCurrentLineComplete && !box.IsQuestion)
                {
                    if (box.CurrentLine != lastLine) { lastLine = box.CurrentLine; held = 0f; say("  " + lastLine); }
                    if ((held += 1f / 60f) >= HoldFor(lastLine)) { box.Advance(); held = 0f; }
                }
                Frames(1);
                continue;
            }
            if (!game.ScriptRunning && game.State == GameState.Overworld && i > 2) return null;
            Frames(1);
        }
        return null;
    }

    // How long a written line is left on the screen: a second and a little for every word
    static float HoldFor(string? line) => Math.Min(3.5f, 1f + 0.03f * (line?.Length ?? 0));
}
