partial class Harness
{
    // Not part of `all` but the end of `world`: the Distortion World's floors, islands over nothing, from where the rift
    // at Spear Pillar puts the player down to Giratina's room (its light is the same at every hour), and the models that
    // stood in for the north's last landmarks: Sunyshore's sea stack, Snowpoint's harbour storehouse and its drifts, and
    // Spear Pillar's rifts (which stand on the torn Spear Pillar of plan 02 · S12's scene, put on the pillar for the picture)
    // DISTORTION_PART=walls: the walls and the ceiling that are walked on alone
    public void DistortionMode()
    {
        string part = Environment.GetEnvironmentVariable("DISTORTION_PART") ?? "";
        if (part is "" or "walls") DistortionWalls();
        if (part is "" or "slabs") DistortionSlabs();
        if (part is "" or "falls") DistortionFalls();
        if (part is "" or "lair") DistortionLair();
        if (part == "sky") { DistortionSky(); return; }
        if (part == "over") { DistortionOver(); return; }
        if (part == "keepers") { DistortionKeepers(); return; }
        if (part == "lair") return;
        if (part == "times") { DistortionTimes(); return; }
        if (part is "walls" or "slabs" or "falls") return;
        (string Name, string Map, int X, int Y, Direction Facing)[] distorted =
        {
            ("wh0_distortion_1f", "DistortionWorld1F", 34, 30, Direction.Down), ("wh1_distortion_1f_slab", "DistortionWorld1F", 20, 42, Direction.Down),
            ("wh2_distortion_b1f", "DistortionWorldB1F", 24, 12, Direction.Right), ("wh3_distortion_b2f_stones", "DistortionWorldB2F", 18, 25, Direction.Up),
            ("wh4_distortion_b2f_upper", "DistortionWorldB2F", 34, 38, Direction.Up), ("wh5_distortion_b3f", "DistortionWorldB3F", 18, 22, Direction.Down),
            ("wh6_distortion_b4f", "DistortionWorldB4F", 12, 12, Direction.Down), ("wh7_distortion_b5f", "DistortionWorldB5F", 30, 33, Direction.Up),
            ("wh8_distortion_b6f", "DistortionWorldB6F", 25, 28, Direction.Right), ("wh9_distortion_b7f", "DistortionWorldB7F", 11, 44, Direction.Up),
            ("whg_distortion_giratina_room", "DistortionWorldGiratinaRoom", 15, 20, Direction.Up),
            ("wht_distortion_turnback_room", "DistortionWorldTurnbackCaveRoom", 46, 45, Direction.Down)
        };
        foreach (var (name, map, x, y, facing) in distorted)
        {
            // DISTORTION_TIMES=1: what the void and all that floats in it cost, ten frames with and ten without by turns
            if (Environment.GetEnvironmentVariable("DISTORTION_TIMES") == "1")
            {
                At(map, x, y, facing); Frames(60);
                var spent = new[] { new List<double>(), new List<double>() };
                for (int i = 0; i < 400; i++)
                {
                    int with = i / 10 % 2;
                    game.World.NoVoidLife = with == 0;
                    var watch = System.Diagnostics.Stopwatch.StartNew();
                    Frames(1);
                    if (i % 10 > 0) spent[with].Add(watch.Elapsed.TotalMilliseconds);
                }
                game.World.NoVoidLife = false;
                foreach (var list in spent) list.Sort();
                double Share(int with, double at) => spent[with][(int)(spent[with].Count * at)];
                Console.WriteLine($"  {name}: floor {Share(0, 0.1):F2} without, {Share(1, 0.1):F2} with; median {Share(0, 0.5):F2} without, {Share(1, 0.5):F2} with ms; {game.World.VoidPiecesNow.Count} pieces");
                continue;
            }
            At(map, x, y, facing); Frames(2); Shot(name);
        }
        // The shadow on its way through the void, twice, and the same place a moment on
        foreach (var (name, map, x, y) in new[] { ("whs_shadow_1f", "DistortionWorld1F", 20, 42), ("whs_shadow_b2f", "DistortionWorldB2F", 34, 38) })
        {
            At(map, x, y, Direction.Down);
            double wait = (Distortion.ShadowEvery - (game.World.Life.Now + 31.0) % Distortion.ShadowEvery) + Distortion.ShadowFor * 0.45;
            Skip((float)wait); Shot(name); Skip(2f); Shot(name + "_on");
        }
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        At("DistortionWorld1F", 34, 30, Direction.Down); Frames(2); Shot("whn_distortion_1f_night");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // The north's landmarks that had stand-ins until now
        // (seen from the water south of it, surfing)
        At("Sinnoh", 882, 765, Direction.Up);
        game.Player.SetMode(TravelMode.Surfing);
        Frames(2); Shot("wi0_sunyshore_sea_stack");
        game.Player.SetMode(TravelMode.OnFoot);
        At("Sinnoh", 375, 246, Direction.Up); Frames(2); Shot("wi1_snowpoint_storehouse");
        var pillar = MapDatabase.Get("SpearPillar");
        var rifts = new[]
        {
            new Prop { Type = PropType.RiftShadow, X = 28, Y = 20, Width = 7, Depth = 7, Height = 0.5f, Model = "d5_ana_pl" },
            new Prop { Type = PropType.Rift, X = 29, Y = 23, Width = 1, Depth = 1, Height = 5.6f, Model = "d5_ana_d" },
            new Prop { Type = PropType.Rift, X = 33, Y = 23, Width = 1, Depth = 1, Height = 5.6f, Model = "d5_ana_p" }
        };
        var renderer = game.World;
        pillar.Props.AddRange(rifts);
        renderer.Forget(pillar, 0, 0, pillar.Width, pillar.Height);
        At("SpearPillar", 31, 28, Direction.Up); Frames(2); Shot("wi2_spear_pillar_rifts");
        foreach (var rift in rifts) pillar.Props.Remove(rift);
        renderer.Forget(pillar, 0, 0, pillar.Width, pillar.Height);
    }

    // Giratina coming down on the last stone, by the room's own script, and hanging there
    private void DistortionLair()
    {
        At("DistortionWorldGiratinaRoom", 15, 17, Direction.Up); Frames(4);
        game.Story.SetVar("VAR_DISTORTION_WORLD_PROGRESS", 12);
        engine.Steering = (Direction.Up, false);
        for (int i = 0; i < 120 && game.ScriptNow == null; i++) Frames(1);
        engine.Steering = (null, false);
        for (int i = 0; i < 14; i++) { Frames(24); Shot($"whg2_lair_{i:00}"); }
        engine.Steering = null;
    }

    // What a frame costs on the floors, near a wall, on it and on the ceiling
    private void DistortionTimes()
    {
        foreach (var (name, map, x, y) in new[]
        {
            ("1f", "DistortionWorld1F", 34, 30), ("b2f_floor", "DistortionWorldB2F", 34, 38), ("b2f_lean", "DistortionWorldB2F", 16, 22), ("b2f_wall", "DistortionWorldB2F", 74, 20), ("b3f_floor", "DistortionWorldB3F", 18, 22),
            ("b3f_lean", "DistortionWorldB3F", 10, 28), ("b3f_wall", "DistortionWorldB3F", 75, 33), ("b4f_floor", "DistortionWorldB4F", 30, 23), ("b4f_wall", "DistortionWorldB4F", 74, 24), ("b4f_ceiling", "DistortionWorldB4F", 106, 30), ("b4f_fall", "DistortionWorldB4F", 108, 43), ("b5f_fall", "DistortionWorldB5F", 45, 43), ("b6f_keepers", "DistortionWorldB6F", 29, 24), ("waves", "DistortionWorldB4F", 12, 12), ("lair", "DistortionWorldGiratinaRoom", 15, 15), ("over", "DistortionWorldB4F", 30, 23)
        })
        {
            if (Environment.GetEnvironmentVariable("SHOTS_ONLY") is { Length: > 0 } only && !name.Contains(only)) continue;
            At(map, x, y, Direction.Up); Frames(60);
            var spent = new List<double>();
            if (name == "over") game.World.Life.Effect(game.Map, SceneEffect.Shadow, x, y, 9f, Direction.Right, false);
            for (int i = 0; i < 200; i++) { if (name == "waves" && i % 15 == 0) game.World.Life.Wave(x + 0.5f, y + 0.5f, i % 60 == 0 ? 12f : 2.9f); var watch = System.Diagnostics.Stopwatch.StartNew(); Frames(1); spent.Add(watch.Elapsed.TotalMilliseconds); }
            spent.Sort();
            Console.WriteLine($"  {name}: floor {spent[20]:F2}, median {spent[100]:F2}, worst tenth {spent[180]:F2} ms");
        }
    }

    // The water on B4F's ceiling, its fall, B5F's pool and the way up it again, a shot every third of a second
    private void DistortionFalls()
    {
        foreach (var (name, map, x, y, way) in new[] { ("whf1_ceiling", "DistortionWorldB4F", 108, 43, Direction.Left), ("whf2_pool", "DistortionWorldB5F", 45, 43, Direction.Right) })
        {
            At(map, x, y, way); game.Player.SetMode(TravelMode.Surfing); Frames(4); Shot(name + "_0");
            engine.Steering = (way, false);
            for (int i = 1; i <= 14; i++) { Frames(20); if (game.Map.Name != map) engine.Steering = (null, false); Shot($"{name}_{i:00}"); }
            engine.Steering = null;
            game.Player.SetMode(TravelMode.OnFoot);
        }
    }

    // The slabs that carry: across B2F's drop, between its two levels, and down from a floor to the next and up again
    // The guardians beyond their pits on B6F, one going home, a boulder at rest, the stones coming up, and Cyrus across B4F's gap
    private void DistortionKeepers()
    {
        var story = game.Story;
        foreach (var (who, x, y) in new[] { ("mesprit", 13, 31), ("uxie", 29, 24), ("azelf", 41, 28) })
        {
            At("DistortionWorldB6F", x, y, Direction.Up); Frames(40); Shot($"whk1_{who}");
            story.Set($"FLAG_DISTORTION_WORLD_{who.ToUpperInvariant()}_BOULDER_IN_PIT");
            for (int i = 0; i < 4; i++) { Skip(0.25f); Shot($"whk2_{who}_home_{i}"); }
            Skip(1f); Shot($"whk3_{who}_at_rest");
        }
        At("DistortionWorldB6F", 29, 42, Direction.Down); Frames(20); Shot("whk4_before_the_stones");
        story.Set("FLAG_DISTORTION_WORLD_STEPPING_STONES");
        for (int i = 0; i < 5; i++) { Skip(0.3f); Shot($"whk5_stones_{i}"); }
        story.SetVar("VAR_DISTORTION_WORLD_PROGRESS", 6);
        At("DistortionWorldB4F", 22, 28, Direction.Down); game.ArriveOnMap();
        for (int i = 0; i < 7; i++) { Skip(0.6f); Shot($"whk6_cyrus_{i}"); }
    }

    // Giratina going over the picture each way, and gone overhead once it is beaten
    private void DistortionOver()
    {
        foreach (var (name, map, x, y, way) in new[] { ("1f_right", "DistortionWorld1F", 34, 30, Direction.Right), ("b4f_up", "DistortionWorldB4F", 41, 22, Direction.Up), ("room_left", "DistortionWorldGiratinaRoom", 15, 19, Direction.Left) })
        {
            At(map, x, y, Direction.Down); Frames(20);
            game.World.Life.Effect(game.Map, SceneEffect.Shadow, x, y, 2f, way, false);
            for (int i = 0; i < 5; i++) { Skip(0.35f); Shot($"who1_{name}_{i}"); }
        }
        At("DistortionWorldGiratinaRoom", 15, 15, Direction.Up);
        var lord = game.Map.Everyone.First(n => n.Key == "giratina");
        game.Story.SetVar("VAR_DISTORTION_WORLD_PROGRESS", 13);
        lord.Forced = true; game.Map.ApplyPresence(game.Story.Has); Frames(60); game.World.Camera.Pan(15.5f, 11.5f, 0.1f); Frames(10); Shot("who2_there");
        lord.Forced = false; game.Map.ApplyPresence(game.Story.Has);
        for (int i = 0; i < 6; i++) { Skip(0.27f); Shot($"who3_leaves_{i}"); }
    }

    // Each floor under its own sky, the stone answering a step and a landing, a bolt far off, and Turnback Cave's Giratina
    private void DistortionSky()
    {
        foreach (var (name, map, x, y) in new[]
        {
            ("1f", "DistortionWorld1F", 20, 42), ("b1f", "DistortionWorldB1F", 24, 12), ("b2f", "DistortionWorldB2F", 34, 38), ("b3f", "DistortionWorldB3F", 18, 22), ("b4f", "DistortionWorldB4F", 22, 28),
            ("b5f", "DistortionWorldB5F", 30, 33), ("b6f", "DistortionWorldB6F", 29, 41), ("b7f", "DistortionWorldB7F", 11, 48), ("room", "DistortionWorldGiratinaRoom", 15, 18)
        })
        { At(map, x, y, Direction.Down); Frames(20); Shot($"why1_{name}"); }
        At("DistortionWorldB4F", 12, 12, Direction.Down); Frames(10);
        game.World.Life.Wave(12.5f, 12.5f, 2.9f);
        for (int i = 0; i < 3; i++) { Skip(0.15f); Shot($"why2_step_{i}"); }
        game.World.Life.Wave(12.5f, 12.5f, 12f);
        for (int i = 0; i < 4; i++) { Skip(0.4f); Shot($"why3_wave_{i}"); }
        At("DistortionWorldB2F", 34, 38, Direction.Down);
        Skip((float)(Distortion.BoltEvery - (game.World.Life.Now + 8.0) % Distortion.BoltEvery) + 0.04f); Shot("why4_bolt");
        At("TurnbackCaveGiratinaRoom", 11, 17, Direction.Up); Frames(60); Shot("why5_turnback");
        game.Map.Everyone.First(n => n.Key == "giratina").Forced = false; game.Map.ApplyPresence(game.Story.Has);
        for (int i = 0; i < 3; i++) { Skip(0.45f); Shot($"why6_sinks_{i}"); }
    }

    private void DistortionSlabs()
    {
        foreach (var (name, map, x, y, way) in new[]
        {
            ("whr1_stone", "DistortionWorldB2F", 18, 24, Direction.Down), ("whr2_level", "DistortionWorldB2F", 34, 37, Direction.Up),
            ("whr3_down", "DistortionWorld1F", 19, 43, Direction.Down), ("whr4_up", "DistortionWorldB1F", 40, 18, Direction.Down)
        })
        {
            At(map, x, y, way); Frames(4);
            engine.Steering = (way, false);
            for (int i = 0; i < 90 && !engine.RidingAPanel; i++) Frames(1);
            engine.Steering = (null, false);
            for (int i = 1; i <= 9 && engine.RidingAPanel; i++) { Frames(22); Shot($"{name}_{i}"); }
            for (int i = 0; i < 240 && engine.RidingAPanel; i++) Frames(1);
            Frames(20); Shot(name + "_z_off");
            Console.WriteLine($"  {name}: at {game.Map.Name} {game.Player.GridX}, {game.Player.GridY}");
            engine.Steering = null;
        }
    }

    // Where gravity turns: coming near each wall, the step onto it at three moments, and along it
    private void DistortionWalls()
    {
        (string Name, string Map, int X, int Y, Direction Way, (int X, int Y)[] On)[] walls =
        {
            ("whw1_b1f", "DistortionWorldB1F", 12, 23, Direction.Left, new[] { (75, 20), (74, 14) }),
            ("whw2_b2f", "DistortionWorldB2F", 16, 22, Direction.Left, new[] { (77, 22), (74, 20), (73, 16) }),
            ("whw3_b2f_top", "DistortionWorldB2F", 16, 15, Direction.Left, Array.Empty<(int, int)>()),
            ("whw4_b3f", "DistortionWorldB3F", 10, 28, Direction.Left, new[] { (75, 33) }),
            ("whw5_b4f", "DistortionWorldB4F", 48, 22, Direction.Right, new[] { (74, 24), (79, 28) }),
            ("whw6_b4f_ceiling", "DistortionWorldB4F", 80, 28, Direction.Right, new[] { (106, 30), (108, 36) }),
            ("whw7_turnback", "DistortionWorldTurnbackCaveRoom", 48, 37, Direction.Right, new[] { (73, 31) })
        };
        foreach (var (name, map, x, y, way, on) in walls)
        {
            At(map, x, y, way); Frames(4); Shot(name + "_a_before");
            engine.Steering = (way, false);
            for (int i = 0; i < 90 && game.Player.TurningOver == null; i++) Frames(1);
            foreach (float at in new[] { 0.3f, 0.5f, 0.75f })
            {
                for (int i = 0; i < 90 && game.Player.TurningOver is { } t && t.Progress < at; i++) Frames(1);
                Shot($"{name}_b_turning_{(int)(at * 100)}");
            }
            engine.Steering = (null, false);
            for (int i = 0; i < 90 && game.Player.IsMoving; i++) Frames(1);
            Frames(10); Shot(name + "_c_on");
            Console.WriteLine($"  {name}: at {game.Player.GridX}, {game.Player.GridY}, the world turned {game.World.WorldRoll * 180f / MathF.PI:F0} degrees");
            engine.Steering = null;
            foreach (var (ox, oy) in on) { At(map, ox, oy, Direction.Up); Frames(4); Shot($"{name}_d_{ox}_{oy}"); }
        }
    }
}
