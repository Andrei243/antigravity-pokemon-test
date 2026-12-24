partial class Harness
{
    // ---------------------------------------------------------------- plan 49 · LB0, the prototype gate of battles in real time

    /// <summary>
    /// The seed whose minute has something of everything in it (`LIVEPROTO_SCAN=1` prints what each seed's holds): moves
    /// that land both ways, one dodged, one walked out of, the trainer hit and a third hit's stun.
    /// </summary>
    const uint LiveProtoSeed = 71;

    static string WindUpName(WindUpLook look) => look switch { WindUpLook.Band => "a_band", WindUpLook.Marks => "b_marks", _ => "c_glow" };

    /// <summary>
    /// Plan 49 · LB0 (not part of <c>all</c>; nothing of it reaches the game): a minute of a battle on a clock between the
    /// era's Chikorita and a wild Pikachu, both and the trainer driven by a first mind, run with no window
    /// (<see cref="LiveProtoSim"/>) and written out tick by tick with its log (<c>lb_minute.txt</c>), then pictures of
    /// ticks of that same minute (<c>lb00</c> to <c>lb09</c>): the widened stage, the follow camera at two heights, the
    /// three looks of a wind-up's shape on a band and on circles at both heights, the cooldown rings, the trainer hit, a
    /// dodge and a landing. `liveproto minute` is the run alone; `liveproto film` also writes the first half minute as two films, one to a camera height, the
    /// look of the wind-ups changing every ten seconds. No timings.
    /// </summary>
    public void LiveProtoMode()
    {
        var sim = LiveMinute(outDir);

        var scene = new LiveProtoScene(game.RenderContext, sim);
        LiveTick T(int tick) => sim.Ticks[Math.Clamp(tick, 1, sim.Ticks.Count) - 1];
        LiveAct Act(string move, Func<LiveAct, bool> also = null) =>
            sim.Acts.FirstOrDefault(a => a.Row.Name == move && a.Land + 20 < sim.Ticks.Count && (also == null || also(a))) ?? sim.Acts.First(a => a.Row.Name == move);

        void Shoot(string name, int tick, WindUpLook look = WindUpLook.Glow, bool high = false, float hour = 12f)
        {
            if (!Wanted(name)) return;
            scene.Look = look;
            scene.High = high;
            scene.Hour = hour;
            var t = T(tick);
            LiveFrame(scene, t);
            var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
            Raylib.ImageFlipVertical(ref img);
            if (!native4K) Raylib.ImageResize(ref img, GameEngine.VirtualWidth, GameEngine.VirtualHeight);
            Save(img, name);
            var b = t.Bodies;
            Console.WriteLine($"  {name}: tick {t.Tick} ({t.Tick / 30.0:0.00} s), trainer {b[0].X},{b[0].Z}, Chikorita {b[1].X},{b[1].Z} HP {b[1].HP}, Pikachu {b[2].X},{b[2].Z} HP {b[2].HP}"
                + string.Concat(t.Acts.Where(a => a != null).Select(a => $", {a.Row.Name} {(t.Tick < a.Land ? $"{(t.Tick - a.Start) * 100 / (a.Land - a.Start)}% on" : "landed")}")));
        }
        int Into(LiveAct a, double share) => a.Start + (int)Math.Round((a.Land - a.Start) * share);

        // The whole arena from over the houses' side, then the two heights of the follow camera on one tick
        var first = sim.Acts.First(a => a.Who == 2 && a.Row.Shape == LiveShape.Line);
        scene.Overview = new Camera3D(new Vector3(9.5f, 9.6f, 14.5f), new Vector3(0, 0, -0.6f), Vector3.UnitY, 44f, CameraProjection.Perspective);
        Shoot("lb00_arena", Into(first, 0.7));
        scene.Overview = null;
        int open = first.Start - 4;
        Shoot("lb01_camera_low", open);
        Shoot("lb02_camera_high", open, high: true);

        // The three looks: each on the same tick of a band laid at the player's side and of two circles, at both heights
        var band = Act("Thunderbolt", a => a.HitTrainer);
        var spot = Act("Thunder");
        var round = Act("Discharge");
        int shot = 3;
        foreach (var look in new[] { WindUpLook.Band, WindUpLook.Marks, WindUpLook.Glow })
        {
            string name = $"lb0{shot++}_windup_{WindUpName(look)}";
            Shoot(name + "_line_low", Into(band, 0.6), look);
            Shoot(name + "_line_high", Into(band, 0.6), look, high: true);
            Shoot(name + "_circle_low", Into(spot, 0.6), look);
            Shoot(name + "_circle_high", Into(spot, 0.6), look, high: true);
            Shoot(name + "_round_high", Into(round, 0.6), look, high: true);
        }

        // The rings: the tick with the most moves on their way back, each at another share of it
        var rings = sim.Ticks.Where(t => t.FaintedAt < 0 && t.Acts[1] == null && t.Tick - t.Bodies[0].HitAt > 30).MaxBy(t =>
            t.Ready.Count(r => r > t.Tick) * 100 - (t.Ready.Any(r => r <= t.Tick) ? 0 : 150));
        Shoot("lb06_cooldown_rings", rings.Tick, high: true);
        // The trainer hit, and the third hit's stun
        var hit = Act("Thunderbolt", a => a.HitTrainer);
        Shoot("lb07_trainer_hit", hit.Land + 4);
        if (sim.Ticks.FirstOrDefault(t => t.StunUntil > t.Tick) is { } stunned) Shoot("lb07b_trainer_third_hit_stun", stunned.Tick + 5, high: true);
        // A dodge half way out of a shape, and the same move landing on nothing
        var dodged = sim.Ticks.First(t => t.Bodies[1].DodgeStart == t.Tick && t.Acts[2] is { } a && a.SteppedOut);
        Shoot("lb08_dodge", dodged.Tick + 4, high: true);
        Shoot("lb08b_lands_on_nothing", dodged.Acts[2].Land + 3, high: true);
        // A landing with its own effect, each way, and the three looks after dark
        var leaf = Act("Razor Leaf", a => a.HitFoe && a.Land - sim.Ticks[a.Land + 2].Bodies[0].HitAt is < 0 or > 30);
        Shoot("lb09_landing", leaf.Land + 3);
        Shoot("lb09b_landing_thunder", spot.Land + 2, high: true);
        foreach (var look in new[] { WindUpLook.Band, WindUpLook.Marks, WindUpLook.Glow })
            Shoot($"lb09n_night_{WindUpName(look)}", Into(band, 0.6), look, high: true, hour: 22f);

        if (args.Contains("film")) LiveFilms(scene, sim);
        scene.Unload();
    }

    /// <summary>
    /// The minute alone, which needs no window and no game (`liveproto minute` runs only this, before either is made):
    /// played twice from the one seed, every tick and the log printed and written to <c>lb_minute.txt</c>.
    /// </summary>
    public static LiveProtoSim LiveMinute(string outDir)
    {
        if (Environment.GetEnvironmentVariable("LIVEPROTO_SCAN") == "1") ScanLiveSeeds();
        var sim = new LiveProtoSim(LiveProtoSeed);
        string told = sim.Tell();
        File.WriteAllText(Path.Combine(outDir, "lb_minute.txt"), told);
        Console.WriteLine(told);
        Console.WriteLine(new LiveProtoSim(LiveProtoSeed).Tell() == told ? "  the same seed gave the same minute twice, to the character" : "!! the same seed gave two different minutes");
        TellLiveRun(sim);
        return sim;
    }

    /// <summary>A tick rendered into the virtual screen at the game's own preset; the hidden window is swapped so the driver keeps up.</summary>
    void LiveFrame(LiveProtoScene scene, LiveTick t)
    {
        scene.Render(t);
        scene.Composite(game.VirtualScreen, t);
        Raylib.BeginDrawing();
        Raylib.EndDrawing();
    }

    void LiveFilms(LiveProtoScene scene, LiveProtoSim sim)
    {
        const int ticks = 900, look = 300;
        foreach (bool high in new[] { false, true })
        {
            string name = high ? "lb_film_high" : "lb_film_low", folder = Path.Combine(outDir, name);
            Directory.CreateDirectory(folder);
            scene.High = high;
            scene.Hour = 12f;
            for (int i = 0; i < ticks; i++)
            {
                scene.Look = (WindUpLook)(i / look);
                scene.Caption = $"{(high ? "Camera high" : "Camera low")}, wind-up {(scene.Look == WindUpLook.Band ? "(a) flat band" : scene.Look == WindUpLook.Marks ? "(b) ring of marks" : "(c) glow that fills")}";
                LiveFrame(scene, sim.Ticks[i]);
                var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
                Raylib.ImageFlipVertical(ref img);
                Raylib.ImageResize(ref img, 1280, 720);
                Raylib.ExportImage(img, Path.Combine(folder, $"f{i:000000}.png"));
                Raylib.UnloadImage(img);
            }
            scene.Caption = null;
            string mp4 = Path.Combine(outDir, name + ".mp4");
            string arguments = $"-y -framerate {LiveProtoSim.TicksPerSecond} -i \"{Path.Combine(folder, "f%06d.png")}\" -c:v libx264 -crf 18 -pix_fmt yuv420p \"{mp4}\"";
            if (FindFfmpeg() is not { } ffmpeg) { Console.WriteLine($"  no ffmpeg: ffmpeg {arguments}"); continue; }
            var run = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo(ffmpeg, arguments) { RedirectStandardError = true, UseShellExecute = false });
            run.StandardError.ReadToEnd();
            run.WaitForExit();
            Console.WriteLine(run.ExitCode == 0 ? $"wrote {name}.mp4" : $"!! ffmpeg ended with {run.ExitCode}");
            if (run.ExitCode == 0) Directory.Delete(folder, recursive: true);
        }
    }

    /// <summary>The moves' rows and what the minute came to: what decisions 3 to 5 are answered from beside the pictures.</summary>
    static void TellLiveRun(LiveProtoSim sim)
    {
        for (int who = 1; who < 3; who++)
        {
            Console.WriteLine($"  {(who == 1 ? "Chikorita" : "Pikachu")}'s moves on the clock (level {LiveProtoSim.Level}, HP {sim.Team[who].MaxHP}):");
            foreach (var row in sim.Rows[who]) Console.WriteLine($"    {row}, told {sim.Acts.Count(a => a.Who == who && a.Row.Name == row.Name)} times, hit {sim.Acts.Count(a => a.Who == who && a.Row.Name == row.Name && a.HitFoe)}");
        }
        double beats = sim.Beats;
        Console.WriteLine($"  the minute: {sim.Acts.Count} moves told ({sim.Acts.Count(a => a.Who == 1)} by Chikorita, {sim.Acts.Count(a => a.Who == 2)} by Pikachu), {sim.Hits} landed, {sim.Dodges} dodged, {sim.WalkedOut} walked out of, the trainer hit {sim.TrainerHits} times and Chikorita stunned {sim.Stuns} times");
        Console.WriteLine($"  {sim.Beats} beats of 1.5 s were counted: {sim.Acts.Count(a => a.Who == 1) / beats:0.00} of Chikorita's moves and {sim.Acts.Count(a => a.Who == 2) / beats:0.00} of Pikachu's to a beat (a turn has one of each)");
        foreach (var (ticks, winner) in sim.Bouts) Console.WriteLine($"  a bout of {ticks / 30.0:0.0} s ({ticks / (double)LiveProtoSim.Beat:0.0} beats), won by {(winner == 1 ? "Chikorita" : "the wild Pikachu")}");
    }

    static void ScanLiveSeeds()
    {
        var runs = new List<LiveProtoSim>();
        for (uint seed = 1; seed <= 200; seed++)
        {
            var sim = new LiveProtoSim(seed);
            runs.Add(sim);
            bool dodge = sim.Ticks.Any(t => t.Bodies[1].DodgeStart == t.Tick && t.Acts[2] is { SteppedOut: true });
            Console.WriteLine($"seed {seed,3}: {sim.Acts.Count} moves, {sim.Hits} hit, {sim.Dodges} dodged{(dodge ? " (Chikorita too)" : "")}, {sim.WalkedOut} walked out, trainer {sim.TrainerHits}, stuns {sim.Stuns}, "
                + $"moves used {sim.Acts.Select(a => a.Row.Name).Distinct().Count()}/8, bolts on the trainer {sim.Acts.Count(a => a.Row.Name == "Thunderbolt" && a.HitTrainer)}, bouts {string.Join(" ", sim.Bouts.Select(b => $"{b.Ticks / 30.0:0}s:{(b.Winner == 1 ? "C" : "P")}"))}");
        }
        // All of them together: how long a bout is, who wins, how many moves to a beat, how often each move lands
        var bouts = runs.SelectMany(r => r.Bouts).ToList();
        var landed = runs.SelectMany(r => r.Acts.Where(a => a.Land <= r.Ticks.Count)).ToList();
        Console.WriteLine($"all: {bouts.Count} bouts, {bouts.Average(b => b.Ticks) / 30:0.0} s on average ({bouts.Min(b => b.Ticks) / 30.0:0.0} to {bouts.Max(b => b.Ticks) / 30.0:0.0}), Chikorita won {bouts.Count(b => b.Winner == 1) * 100 / bouts.Count}%, {runs.Sum(r => r.Acts.Count) / 2.0 / runs.Sum(r => r.Beats):0.00} moves of each to a beat, the trainer hit {runs.Average(r => r.TrainerHits):0.0} times a minute");
        foreach (var move in landed.GroupBy(a => a.Row.Name)) Console.WriteLine($"all: {move.Key} landed {move.Count(a => a.HitFoe) * 100 / move.Count()}% of {move.Count()} times");
    }
}
