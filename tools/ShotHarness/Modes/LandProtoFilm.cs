using PokemonPlatinumEngine.Graphics.OpenWorld;

partial class Harness
{
    /// <summary>
    /// Plan 50 · IP0's half minute: the player walks over a Paldean meadow to a wild Pokémon, the ball flies and the camera
    /// swings round with no curtain, and a battle of the game's own engine (its rules, its log, its lines, its boxes) is
    /// fought and won on that grass, after which the player walks on. The engine's clock waits while a body is on its way
    /// (<see cref="LandAct.CueAge"/>) and is otherwise its own; nothing is asked of it that the game doesn't ask.
    /// </summary>
    void LandFilm(LandSite site)
    {
        const int fps = 30;
        const float dt = 1f / fps;
        string name = "ip_film", folder = Path.Combine(outDir, name);
        if (Directory.Exists(folder)) Directory.Delete(folder, true);
        Directory.CreateDirectory(folder);
        var s = Settle(site, "Sprigatito", "Lechonk");
        var land = s.Land;
        int[] chosen = { 0, 1, 0, 0, 0, 0, 0, 0 };
        BattleEngine Fight(uint seed) => LandBattle("Sprigatito", "Lechonk", new[] { "Tackle", "Magical Leaf", "Swords Dance", "Protect" }, new[] { "Body Slam", "Tackle" }, 24, 21, seed);
        // A battle with something of everything in it, looked for by playing each seed's out unseen: won in three turns,
        // a leap of the foe's, a critical hit, nobody paralysed or missing
        uint chosenSeed = 0;
        for (uint seed = 1; seed <= 400 && chosenSeed == 0; seed++)
        {
            var b = Fight(seed);
            var lines = new List<string>();
            int turns = 0;
            for (int i = 0; i < 6000 && !b.IsBattleOver; i++)
            {
                b.Update(1f / 20f);
                if (b.CurrentMessage != null && (lines.Count == 0 || lines[^1] != b.CurrentMessage)) lines.Add(b.CurrentMessage);
                if (b.HUD.MenuState == BattleMenuState.Main) b.SelectMainMenuOption(0);
                else if (b.HUD.MenuState == BattleMenuState.Moves) b.SelectMove(chosen[Math.Min(turns++, chosen.Length - 1)]);
                else if (i % 30 == 29 && b.IsWaitingForConfirm) b.ConfirmMessage();
            }
            bool Has(string text) => lines.Any(l => l.Contains(text, StringComparison.OrdinalIgnoreCase));
            if (b.Result == BattleResult.PlayerVictory && turns == 3 && Has("Body Slam") && Has("critical") && !Has("paraly") && !Has("miss") && !Has("grew")) chosenSeed = seed;
        }
        Console.WriteLine(chosenSeed == 0 ? "!! no seed has the battle the film wants" : $"  the film's battle is seed {chosenSeed}");
        var battle = Fight(chosenSeed == 0 ? 12 : chosenSeed);
        var anim = battle.Anim;
        float time = landTime = 300f;

        // The camera: a shot, and an ease from wherever the last one had it
        LandShot kind = LandShot.Behind;
        LandBody looked = null;
        (Vector3 Eye, Vector3 Target, float Lens) shown = default, left = default;
        float eased = 1f, over = 0f, swing = 0f;
        void Cut(LandShot next, float glide = 0f, LandBody at = null)
        {
            if (kind == next && looked == at) return;
            (kind, looked, left, over, eased) = (next, at, shown, glide, glide > 0f ? 0f : 1f);
        }

        // The way there: a dozen metres of grass before the place
        var spot = TrainerSpot(s);
        var ahead = Vector3.Normalize(new Vector3(s.Foe.Home.X - spot.X, 0f, s.Foe.Home.Z - spot.Z));
        trainerFeet = land.Stand(spot.X - ahead.X * 6.6f, spot.Z - ahead.Z * 6.6f);
        trainerYaw = MathF.Atan2(ahead.X, ahead.Z);
        landWalk.Yaw = trainerYaw;

        string phase = "walk";
        float at = 0f, sent = -1f, heard = 0f, menu = 0f, gone = -1f;
        bool boxes = false;
        string line = null;
        LandAct act = null;
        float acted = 0f;
        EffectCue playing = null;
        var seen = new HashSet<EffectCue>();
        int turn = 0, number = 0, written = 0;
        var told = new List<string>();

        void Walk(Vector3 to, float pace)
        {
            var way = to - trainerFeet;
            way.Y = 0f;
            float far = way.Length();
            var step = far < 1e-4f || far < pace * dt ? Vector3.Zero : way / far * pace;
            if (step != Vector3.Zero) { trainerFeet = land.Stand(trainerFeet.X + step.X * dt, trainerFeet.Z + step.Z * dt); trainerYaw = MathF.Atan2(step.X, step.Z); }
            landWalk.Step(dt, new Vector2(step.X, step.Z), trainerYaw);
        }

        for (int frame = 0; frame < fps * 46 && phase != "over"; frame++)
        {
            time += dt;
            at += dt;
            s.Begin(time);
            if (trainerEmoteTime >= 0f) trainerEmoteTime += dt;
            var foeView = anim[BattleSide.Enemy, 0];
            var mineView = anim[BattleSide.Player, 0];

            if (phase == "walk")
            {
                // The wild one roots about in the grass, side on, until it hears them
                s.Mine.Hidden = true;
                bool near = Vector3.Distance(trainerFeet, spot) < 1.3f;
                s.Foe.Yaw = s.Foe.HomeYaw + 1.4f * (1f - (near ? LandGround.Smooth(0f, 0.3f, heard += dt) : 0f));
                s.Foe.Pitch = near ? 0f : 0.16f * MathF.Max(0f, MathF.Sin(at * 3f));
                if (near) { float hop = Math.Clamp(heard / 0.3f, 0f, 1f); s.Foe.Feet.Y += 0.22f * 4f * hop * (1f - hop); }
                Walk(spot, 2.5f);
                if (Vector3.Distance(trainerFeet, spot) < 0.12f) { phase = "battle"; at = 0f; Cut(LandShot.Menu, 1.0f); }
            }
            else
            {
                Walk(trainerFeet, 0f);
                bool held = false;
                if (phase == "battle")
                {
                    // The throw: the arm, the ball over the grass, and the battle's own send-out from the moment it opens
                    if (sent < 0f && mineView.SendOutAge >= 0f) { sent = 0f; (trainerEmote, trainerEmoteTime) = (Emote.Throw, 0f); }
                    if (sent >= 0f && sent < 10f)
                    {
                        float was = sent;
                        sent += dt;
                        const float release = CharacterAnimation.ThrowRelease, flies = 0.55f;
                        var hand = trainerFeet + Vector3.UnitY * 1.35f + ahead * 0.35f;
                        var open = s.Mine.Home + Vector3.UnitY * s.Mine.Metres * 0.6f;
                        held = sent < release + flies;
                        if (sent < release) s.Ball = null;
                        else if (sent < release + flies)
                        {
                            float k = (sent - release) / flies;
                            s.Ball = (BattleBall.Arc(hand, open, 0.9f, k), 0.17f, 0f, k * MathF.Tau * 2f);
                        }
                        else
                        {
                            if (was < release + flies) mineView.SendOutAge = BattleAnimator.SendOutBallTime;
                            float burst = sent - release - flies;
                            if (burst < 0.3f) s.Ball = (open, 0.17f * (1f - burst / 0.3f), LandGround.Smooth(0f, 0.12f, burst), 0f);
                            BattleBall.ReleaseOf(BattleBall.LookOf(BattleBall.DefaultBall)).Emit(s.WorldFx, open, s.Mine.Metres, burst, 3);
                            if (burst > 1.4f) { sent = 10f; trainerEmote = Emote.None; }
                        }
                    }
                    // A body on its way: the battle's clock waits for it
                    if (act != null) held |= acted < act.Lead - BattleAnimator.ImpactTime;
                    if (!held) battle.Update(dt);

                    foreach (var cue in anim.Cues)
                    {
                        if (cue.Kind == CueKind.Move && seen.Add(cue))
                        {
                            act = new LandAct(s, cue.Move, cue.FromSide, ++number);
                            acted = 0f;
                            playing = cue;
                            if (cue.FromSide == BattleSide.Player) (trainerEmote, trainerEmoteTime) = (Emote.Point, 0f);
                            told.Add($"{written / (float)fps:0.0} s {(cue.FromSide == BattleSide.Player ? "Sprigatito" : "Lechonk")}'s {cue.Move} ({act.Way}), its blow {act.Lead:0.00} s on{(cue.Missed ? ", a miss" : cue.Critical ? ", a critical hit" : "")}");
                        }
                        else if (cue.Kind != CueKind.Move) Recipe(s, null, cue);
                    }
                    if (act != null)
                    {
                        acted += dt;
                        act.Apply(acted);
                        if (acted >= act.Lead - BattleAnimator.ImpactTime && anim.Cues.Contains(playing)) Recipe(s, act, playing);
                        // Side on as it goes, and in on the one struck
                        bool critical = playing.Critical && acted > act.Lead - 0.05f;
                        var struck = s.Of(playing.ToSide);
                        if (act.Way == LandWay.Self) Cut(LandShot.Attacker, 0.4f, s.Of(act.User));
                        else if (acted < act.Lead * 0.45f && act.Way == LandWay.Shoot) Cut(LandShot.Attacker, 0.35f, s.Of(act.User));
                        else if (critical) Cut(LandShot.Critical, 0f, struck);
                        else if (acted > act.Lead + 0.02f && acted < act.Lead + 0.6f && act.Way != LandWay.Leap) Cut(LandShot.Target, 0.25f, struck);
                        else if (kind != LandShot.Critical) Cut(LandShot.Track, 0.4f);
                        if (acted > act.End) { act = null; trainerEmote = Emote.None; }
                    }

                    // Whoever has fallen lies where it fell, and is gone in its own light
                    if (foeView.FaintAge >= 0f && gone < 0f && foeView.FaintDelay <= 0f) { gone = 0f; Cut(LandShot.Target, 0.5f, s.Foe); }
                    if (gone >= 0f)
                    {
                        gone += dt;
                        s.Foe.Faint = MathF.Min(0.999f, gone / 0.8f);
                        s.Puff(s.Foe.Home, gone - 0.5f, 77, 0.55f);
                        s.Foe.Flash = LandGround.Smooth(1.5f, 1.9f, gone);
                        s.Foe.Grow = 1f - LandGround.Smooth(1.8f, 2.2f, gone);
                        if (gone > 2.2f) s.Foe.Hidden = true;
                    }
                    if (mineView.SendOutAge >= 0f)
                    {
                        float e = held ? -1f : BattleAnimator.Emerge(mineView.SendOutAge);
                        s.Mine.Hidden = e < 0f;
                        s.Mine.Grow = 0.12f + 0.88f * LandGround.Smooth(0f, 0.7f, MathF.Max(0f, e));
                        s.Mine.Flash = 1f - MathF.Max(0f, e);
                        s.Mine.Entry = MathF.Max(0f, e);
                    }
                    else if (!mineView.Present) s.Mine.Hidden = true;

                    // The lines read on as a player reads them, once what they tell of has been seen
                    if (battle.CurrentMessage != line) { line = battle.CurrentMessage; heard = 0f; if (line != null) told.Add($"{written / (float)fps:0.0} s \"{line.Replace('\n', ' ')}\""); }
                    heard += dt;
                    boxes = sent >= 0f || at > 0.7f;
                    if (battle.HUD.MenuState == BattleMenuState.Main && !battle.IsBattleOver)
                    {
                        if (menu == 0f) { Cut(LandShot.Menu, 0.8f); swing = 0f; }
                        menu += dt;
                        // At the second menu the stick swings the camera round, and home again
                        if (turn == 1) swing = 0.75f * LandGround.Smooth(0.5f, 1.3f, menu) - 0.75f * LandGround.Smooth(1.7f, 2.5f, menu);
                        if (menu > (turn == 1 ? 2.6f : 1.3f)) { battle.SelectMainMenuOption(0); menu = 0.001f; }
                    }
                    else if (battle.HUD.MenuState == BattleMenuState.Moves)
                    {
                        menu += dt;
                        battle.HUD.MoveMenuIndex = chosen[Math.Min(turn, chosen.Length - 1)];
                        if (menu > 0.7f) { battle.SelectMove(chosen[Math.Min(turn, chosen.Length - 1)]); turn++; menu = 0f; swing = 0f; }
                    }
                    else if (battle.IsWaitingForConfirm && act == null && sent is < 0f or >= 10f && heard > 0.85f && (gone < 0f || gone > 1.2f)) { battle.ConfirmMessage(); heard = 0f; }
                    if (battle.IsBattleOver && gone > 2.3f) { phase = "after"; at = 0f; boxes = false; trainerEmote = Emote.None; Cut(LandShot.Behind, 1.1f); }
                }
                else
                {
                    // Won: the Pokémon is drawn back into its light, the camera is home behind the player, and the walk goes on
                    s.Foe.Hidden = true;
                    s.Mine.Flash = LandGround.Smooth(0.1f, 0.4f, at);
                    s.Mine.Grow = 1f - LandGround.Smooth(0.35f, 0.7f, at);
                    s.Mine.Cheer = at < 0.35f ? 0.2f + at : 0f;
                    s.Mine.Hidden = at > 0.7f;
                    if (at > 0.6f) Walk(s.Foe.Home + s.Land.Way(new Vector3(-2.4f, 0, -4f)), 2.5f);
                    if (at > 3.2f) phase = "over";
                }
            }

            // Where the camera is now
            var want = kind == LandShot.Behind ? BehindThem() : ShotOf(s, kind, looked, swing);
            if (eased < 1f)
            {
                eased = MathF.Min(1f, eased + dt / over);
                float k = eased * eased * (3f - 2f * eased);
                // Swung round the target, not through it
                var target = Vector3.Lerp(left.Target, want.Target, k);
                var a = left.Eye - left.Target;
                var b = want.Eye - want.Target;
                float length = a.Length() + (b.Length() - a.Length()) * k;
                float ya = MathF.Atan2(a.X, a.Z), yb = ya + GrownMotion.Wrap(MathF.Atan2(b.X, b.Z) - ya), pa = MathF.Asin(a.Y / a.Length()), pb = MathF.Asin(b.Y / b.Length());
                float yaw = ya + (yb - ya) * k, pitch = pa + (pb - pa) * k;
                var eye = target + new Vector3(MathF.Sin(yaw) * MathF.Cos(pitch), MathF.Sin(pitch), MathF.Cos(yaw) * MathF.Cos(pitch)) * length;
                var down = land.LetDown(eye, target);
                shown = (down.Eye, down.Target, left.Lens + (want.Lens - left.Lens) * k);
            }
            else shown = want;

            LandFrame(s, shown, site.Hour, boxes ? battle : null);
            var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
            Raylib.ImageFlipVertical(ref img);
            Raylib.ImageResize(ref img, 1920, 1080);
            Raylib.ExportImage(img, Path.Combine(folder, $"f{written++:000000}.png"));
            Raylib.UnloadImage(img);
        }
        foreach (var t in told) Console.WriteLine("  " + t);
        Console.WriteLine($"  {name}: {written} frames, {written / (float)fps:0.0} s, ended at \"{phase}\", the battle {battle.Result}");
        string mp4 = Path.Combine(outDir, name + ".mp4");
        string arguments = $"-y -framerate {fps} -i \"{Path.Combine(folder, "f%06d.png")}\" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \"{mp4}\"";
        if (FindFfmpeg() is not { } ffmpeg) { Console.WriteLine($"  no ffmpeg: ffmpeg {arguments}"); return; }
        var run = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo(ffmpeg, arguments) { RedirectStandardError = true, UseShellExecute = false });
        run.StandardError.ReadToEnd();
        run.WaitForExit();
        Console.WriteLine(run.ExitCode == 0 ? $"wrote {mp4}" : $"!! ffmpeg ended with {run.ExitCode}");

        (Vector3 Eye, Vector3 Target, float Lens) BehindThem()
        {
            var target = trainerFeet + Vector3.UnitY * (float)PokemonPlatinumEngine.OpenWorld.OrbitCamera.Above;
            float pitch = (float)(PokemonPlatinumEngine.OpenWorld.OrbitCamera.PitchDegrees * Math.PI / 180), back = (float)PokemonPlatinumEngine.OpenWorld.OrbitCamera.Back;
            var (eye, on) = land.LetDown(target - ahead * back * MathF.Cos(pitch) + Vector3.UnitY * back * MathF.Sin(pitch), target);
            return (eye, on, (float)PokemonPlatinumEngine.OpenWorld.OrbitCamera.LensDegrees);
        }
    }
}
