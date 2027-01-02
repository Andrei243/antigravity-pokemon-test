using PokemonPlatinumEngine.OpenWorld;

// How people and the mount move in an open map, looked at (not part of `all`; 2027-01-02): the player set down at a place
// and steered through a written way (standing, a walk, a run, a turn, a stop; the same astride where REEL_MOUNT=1), a
// camera kept beside them, and every few frames a picture cut round them, laid on one sheet a stretch (reel_<name>_NN).
// REEL_ONLY=film, asked for by name alone (side: the same from beside them): setting off, a walk, the run, two bends and a stop as thirty pictures a second
// (film_00000 on, 1280 by 720), for ffmpeg to make a film of.
// REEL_AT=<map>:<marker>, REEL_WAY=<degrees the way goes>, REEL_FROM=<degrees the camera stands round from the way, 90 the
// side>, REEL_EVERY=<frames between pictures>, REEL_ONLY=<stretches>, REEL_FAR=<metres>, REEL_RAW=1 the stick unshaped
partial class Harness
{
    internal void ReelMode()
    {
        static string Env(string name, string other) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } v ? v : other;
        static double Number(string name, double other) => double.Parse(Env(name, other.ToString(System.Globalization.CultureInfo.InvariantCulture)), System.Globalization.CultureInfo.InvariantCulture);
        // REEL_LEGS=<folder of .glb files>: which of them have jointed legs, each standing and through its four gaits, ten to a
        // sheet (legs_01 on): a walk, a trot and a canter at two moments, a gallop at four
        if (Env("REEL_LEGS", "") is { Length: > 0 } folder)
        {
            ModelOverrides.Folders.Insert(0, folder);
            ModelOverrides.Refresh();
            var rows = new List<(string Name, Image Strip)>();
            int page = 0;
            void Lay()
            {
                if (rows.Count == 0) return;
                var sheet = Raylib.GenImageColor(rows[0].Strip.Width, rows.Count * 170, Color.White);
                for (int i = 0; i < rows.Count; i++)
                {
                    Raylib.ImageDraw(ref sheet, rows[i].Strip, new Rectangle(0, 0, rows[i].Strip.Width, 170), new Rectangle(0, i * 170, rows[i].Strip.Width, 170), Color.White);
                    Raylib.ImageDrawText(ref sheet, rows[i].Name, 6, i * 170 + 4, 20, Color.Black);
                    Raylib.UnloadImage(rows[i].Strip);
                }
                Save(sheet, $"legs_{++page:00}");
                rows.Clear();
            }
            var shown = new (float Gait, float Phase)[] { (-1f, 0f), (0f, 0.1f), (0f, 0.6f), (1f, 0.2f), (1f, 0.45f), (2f, 0.3f), (2f, 0.9f), (3f, 0.05f), (3f, 0.3f), (3f, 0.6f), (3f, 0.9f) };
            foreach (var file in Directory.EnumerateFiles(folder, "*.glb").OrderBy(x => x, StringComparer.Ordinal))
            {
                string species = Path.GetFileNameWithoutExtension(file);
                if (species.Contains('+') || PokemonModels.Get(species).Imported?.Legs is not { } legs) continue;
                Console.WriteLine($"LEGS {species}: reach {legs.Reach:0.00}, bones {legs.Follows.Length}, turned {MathF.Atan2(legs.Straight.M31, legs.Straight.M33) * 57.3f:0}");
                GaitPose Pose(int i)
                {
                    var (gait, phase) = shown[i];
                    float leg = 0.63f, speed = gait switch { < 0.5f => 1.3f, < 1.5f => 3.4f, < 2.5f => 6f, _ => 11f };
                    return new GaitPose(MathF.Max(0f, gait), phase, gait < 0f ? 0f : 1f, GaitMotion.StrideAt(speed, leg) / leg * legs.Reach, 0f, default, 0f, 2f, 0.3f);
                }
                rows.Add((species, PokemonStudio.Strip(game.RenderContext, species, "idle", new float[shown.Length], Enumerable.Repeat(-MathF.PI / 2f + 0.25f, shown.Length).ToArray(), 170, 170, 1.5f, 0.45f, gait: Pose)));
                if (rows.Count == 10) Lay();
            }
            Lay();
            return;
        }
        string where = Env("REEL_AT", "Carpathia:vatra_square");
        var map = engine.OpenMapNamed(where.Split(':')[0])!;
        if (map.Marker(where.Split(':')[1]) is not { } marker) throw new ArgumentException($"{where} is no marker; there are {string.Join(", ", map.Markers.Select(m => m.Name))}");
        bool mount = Env("REEL_MOUNT", "") == "1", raw = Env("REEL_RAW", "") == "1";
        double way = Number("REEL_WAY", 0) * Math.PI / 180, from = Number("REEL_FROM", 90) * Math.PI / 180, far = Number("REEL_FAR", mount ? 6.5 : 4.2);
        int every = (int)Number("REEL_EVERY", 4);
        var only = Env("REEL_ONLY", "").Split(',', StringSplitOptions.RemoveEmptyEntries);
        // A stretch: what the stick does (the way off the reel's own in degrees, null let go; the run button), for how many frames
        var stretches = new (string Name, (double? Way, bool Run, int Frames)[] Steps, int SkipFirst)[]
        {
            ("stand", new (double?, bool, int)[] { (null, false, 64) }, 0),
            ("start", new (double?, bool, int)[] { (null, false, 4), (0, false, 60) }, 0),
            ("walk", new (double?, bool, int)[] { (0, false, 120) }, 70),
            ("run", new (double?, bool, int)[] { (0, true, 120) }, 70),
            ("turn", new (double?, bool, int)[] { (0, true, 70), (90, true, 50) }, 64),
            ("about", new (double?, bool, int)[] { (0, true, 70), (180, true, 60) }, 64),
            ("stop", new (double?, bool, int)[] { (0, true, 70), (null, false, 54) }, 62),
            ("film", new (double?, bool, int)[] { (null, false, 40), (0, false, 110), (0, true, 130), (-35, true, 45), (0, true, 90), (null, false, 75) }, int.MaxValue),
            ("side", new (double?, bool, int)[] { (null, false, 20), (0, false, 90), (0, true, 130), (null, false, 60) }, int.MaxValue),
        };
        if (mount)
        {
            game.Story.Set(MountRules.CarpathiaPonyFlag);
            PokemonModels.Get("Hutulmare");
        }
        // REEL_OWN=1: through the game's own camera; REEL_BIG=90,104: those frames whole as well
        bool own = Env("REEL_OWN", "") == "1";
        var big = Env("REEL_BIG", "").Split(',', StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToHashSet();
        foreach (var (name, steps, skip) in stretches)
        {
            if (only.Length > 0 && !only.Contains(name) || (name is "film" or "side") && !only.Contains(name)) continue;
            bool ownNow = own && name != "side";
            PutInOpenMap(map, marker.Pos, OpenYaw.FromRadians(way));
            game.OpenCamera.Pose(way, 0.2, 5.5);
            Frames(30);
            if (mount && !game.ToggleMount()) Console.WriteLine($"!! the mount refused: {game.WhyNotMount}");
            Frames(mount ? 70 : 60);
            var shots = new List<Image>();
            int f = 0;
            double facing = way;
            OpenVec? wasAt = null;
            foreach (var (turned, run, frames) in steps)
                for (int i = 0; i < frames; i++, f++)
                {
                    var frame = ActionFrame.None;
                    if (turned is { } t)
                    {
                        double a = way + t * Math.PI / 180;
                        frame = new ActionFrame(run ? ActionFrame.Press(GameAction.Run).Down : 0, 0) { MoveX = (sbyte)Math.Round(Math.Sin(a) * 127), MoveY = (sbyte)Math.Round(Math.Cos(a) * 127) };
                    }
                    if (!raw) frame = game.EaseTheStick(frame, 1f / 60f);
                    InputManager.Feed(frame);
                    // The camera beside them, looking a little over their middle
                    var at = OpenVec.Of(game.OpenField!.Player.Pos);
                    if (wasAt is { } b && turned is { } gone && (at.X != b.X || at.Z != b.Z)) facing = way;
                    wasAt = at;
                    double round = facing + from;
                    var look = new Vector3((float)at.X, (float)at.Y + (mount ? 1.15f : 0.85f), (float)at.Z);
                    if (!ownNow) game.OpenView = (look + new Vector3((float)(Math.Sin(round) * far), (float)(far * 0.16), (float)(Math.Cos(round) * far)), look);
                    Frames(1);
                    if ((name is "film" or "side") && f % 2 == 0)
                    {
                        var still = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
                        Raylib.ImageFlipVertical(ref still);
                        Raylib.ImageResize(ref still, 1280, 720);
                        Save(still, $"{name}_{f / 2:00000}");
                    }
                    if (big.Contains(f))
                    {
                        var whole = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
                        Raylib.ImageFlipVertical(ref whole);
                        Raylib.ImageResize(ref whole, 1920, 1080);
                        Save(whole, $"reel_{(mount ? "pony" : "foot")}_{name}_{f:000}");
                    }
                    if (f < skip || (f - skip) % every != 0) continue;
                    if (engine.OpenSceneShown is { } seen)
                        Console.WriteLine($"  {name} {f}: at ({at.X:0.00}, {at.Y:0.00}, {at.Z:0.00}), cycle {seen.Pose.Walk:0.00}, walk {seen.Pose.WalkBlend:0.00}, run {seen.Pose.RunBlend:0.00}, stride {seen.Pose.Stride:0.00}, lean {seen.Pose.Lean * 57.3f:0.0}, yaw {seen.Yaw * 57.3f:0}, stick {frame.MoveX} {frame.MoveY} {(frame.IsDown(GameAction.Run) ? "run" : "walk")}");
                    // (the frame as it was drawn: Capture draws it again, which the motions would take for a frame with no step in it)
                    var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
                    Raylib.ImageFlipVertical(ref img);
                    int w = (int)(img.Height * (mount ? 0.92 : 0.5)), h = (int)(img.Height * 0.86);
                    Raylib.ImageCrop(ref img, new Rectangle((img.Width - w) / 2, (img.Height - h) / 2, w, h));
                    Raylib.ImageResize(ref img, w * 300 / h * 1, 300);
                    shots.Add(img);
                }
            InputManager.Feed(null);
            game.OpenView = null;
            if (mount && engine.OpenSceneShown is not null) game.ToggleMount();
            if (shots.Count == 0) continue;
            int cols = mount ? 6 : 10, cw = shots.Max(s => s.Width), rows = (shots.Count + cols - 1) / cols;
            var sheet = Raylib.GenImageColor(cols * cw, rows * 300, new Color(20, 20, 24, 255));
            for (int i = 0; i < shots.Count; i++)
            {
                Raylib.ImageDraw(ref sheet, shots[i], new Rectangle(0, 0, shots[i].Width, 300), new Rectangle(i % cols * cw, i / cols * 300, shots[i].Width, 300), Color.White);
                Raylib.UnloadImage(shots[i]);
            }
            Save(sheet, $"reel_{(mount ? "pony" : "foot")}_{name}");
        }
    }
}
