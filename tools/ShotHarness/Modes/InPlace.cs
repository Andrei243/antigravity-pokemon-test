using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 50 · IP4: moves played by bodies that really move

    /// <summary>
    /// Plan 50 · IP4 (not part of <c>all</c>; nothing in the game draws a battle on the land yet): <c>inplace [move ...]</c>
    /// plays each move named, or two of each of the seven ways of moving, by the game's own engine on four grounds of
    /// Paldea (a meadow, a hillside, the snow, the water) from the shots a player sees, and lays five moments of each on a
    /// sheet (<c>il_&lt;move&gt;</c>), a row to a ground, today's stage under them. <c>INPLACE_PART=moves|bodies|trails|film</c>
    /// runs one part: <c>bodies</c> one Tackle by a Pokémon of every body plan (<c>il0_bodies</c>), <c>trails</c> what is left on each
    /// ground ten seconds later (<c>il1_trails</c>), <c>film</c> half a minute of a battle (only when named).
    /// <c>INPLACE_BATCH=IP5</c> plays every move a batch has staged (<c>MoveStaging.MovesOf</c>), <c>INPLACE_BOARDS=1</c> lays moves
    /// seven to a sheet instead (<c>il_board_&lt;nn&gt;</c>: a row to a move, three moments on the meadow and the blow on the other
    /// grounds and the stage), from <c>INPLACE_FROM</c> on, and <c>INPLACE_PART=order</c> counts whose turn it is.
    /// <c>INPLACE_GROUNDS=meadow,snow</c> plays on some grounds only. It prints what each frame's checks found
    /// (<c>LandChecks</c>: the blow lands as the body arrives, nothing under the ground or left over it, nobody jumping or
    /// out of the picture, the pieces under their cap); a line that begins with <c>!!</c> is one that failed.
    /// </summary>
    public void InPlaceMode(string[] named)
    {
        if (Environment.GetEnvironmentVariable("INPLACE_PART") == "order") { InPlaceOrder(); return; }
        if (inPlaceQuick)
        {
            engine.Settings.Quality = GraphicsQuality.Low;
            engine.ApplySettings(window: false);
        }
        engine.NewGameRegion = "Paldea";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        Frames(5);
        landMap = engine.OpenMapNamed("Paldea");
        if (landMap == null) { Console.WriteLine("!! no open map called Paldea"); return; }
        game.BattlesOnTheLand = true;
        string part = Environment.GetEnvironmentVariable("INPLACE_PART") ?? "", grounds = Environment.GetEnvironmentVariable("INPLACE_GROUNDS") ?? "";
        bool Part(string name) => part == "" || part.Split(',').Contains(name);
        bool On(string name) => grounds == "" || grounds.Split(',').Contains(name);
        var sites = new List<(string Name, LandSite Site, string Mine, string Foe)>();
        if (On("meadow")) sites.Add(("meadow", FindLand("meadow", 9f, 12f, (0f, 0.05f), wet: false), "Lycanroc", "Mudbray"));
        if (On("hillside")) sites.Add(("hillside", FindLand("hillside", 9.5f, 12f, (0.16f, 0.34f), wet: false), "Lucario", "Mudbray"));
        if (On("snow")) sites.Add(("snow", FindLand("snow", 9f, 12f, (0f, 0.16f), wet: false, cover: OpenCover.Snow), "Lucario", "Mudbray"));
        if (On("water")) sites.Add(("water", FindLand("shore", 9f, 12f, (0f, 0.09f), wet: true), "Floatzel", "Psyduck"));
        sites.RemoveAll(s => s.Site == null);
        sites = InPlaceWho(sites);
        var moves = named.Length > 0 ? named : new[] { "Tackle", "Iron Tail", "Body Slam", "Bounce", "Dig", "Phantom Force", "Flamethrower", "Hydro Pump", "Rock Slide", "Icicle Spear", "Surf", "Blizzard", "Earthquake", "Swords Dance" };
        string batch = Environment.GetEnvironmentVariable("INPLACE_BATCH") ?? "";
        if (batch != "")
        {
            var known = MoveStaging.MovesOf(batch).ToHashSet();
            moves = named.Length > 0 ? named.Where(known.Contains).ToArray() : known.ToArray();
            named = moves;
        }
        if (Environment.GetEnvironmentVariable("INPLACE_BOARDS") == "1") { InPlaceBoards(sites, moves); return; }
        if (Part("moves")) InPlaceMoves(sites, moves);
        if (Part("bodies") && named.Length == 0) InPlaceBodies(sites[0].Site);
        if (Part("trails") && named.Length == 0) InPlaceTrails(sites);
        if (part.Split(',').Contains("film")) InPlaceFilm(sites[0].Site);
    }

    int inPlaceWrong;

    /// <summary><c>INPLACE_QUICK=1</c>: the Low preset, every third frame of a move drawn and one in twenty-four of what is skipped, for a whole batch on a card other runs share.</summary>
    readonly bool inPlaceQuick = Environment.GetEnvironmentVariable("INPLACE_QUICK") == "1";

    void InPlaceWrong(string where, string what)
    {
        if (what == null) return;
        inPlaceWrong++;
        Console.WriteLine($"!! {where}: {what}");
    }

    /// <summary>A battle begun at a site, afloat where it is the water's, up to its first menu.</summary>
    BattleEngine InPlaceMeet(string ground, LandSite site, string mine, string foe)
    {
        if (ground != "water")
        {
            var b = LandMeet(site, mine, foe, new[] { "Tackle" });
            ToMainMenu(b);
            return b;
        }
        var way = Vector2.Normalize(site.Foe - site.Own);
        for (float out_ = 12f; out_ < 70f; out_ += 4f)
        {
            var at = site.Foe + way * out_;
            if (landMap.Ground.WaterAt(at.X, at.Y) is not { } water || landMap.Ground.Footing(at.X, at.Y, water + 1, water - 60) is not { } bed || water - bed.Y < 2.2) continue;
            LandTeam(LandMon(mine, 40, "Tackle"), LandMon("Fuecoco", 30));
            engine.Settings.TimeOfDay = TimeOfDay.Day;
            engine.ApplySettings(window: false);
            game.Story.Set("FLAG_PALDEA_MOUNT_SWIM");
            PutInLab(landMap, OpenPos.FromMetres(at.X, water - OpenBody.SwimDepth, at.Y), Math.Atan2(way.X, way.Y) * 180 / Math.PI);
            Skip(0.5);
            if (game.OpenField.Player.Body.Stance != OpenStance.Swimming) return null;
            var feet = game.OpenField.Player.Pos;
            game.MeetWildAt(LandMon(foe, 40, "Splash"), OpenPos.FromMetres(feet.MetresX + way.X, feet.MetresY, feet.MetresZ + way.Y));
            for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
            ToMainMenu(game.Battle!);
            return game.Battle;
        }
        return null;
    }

    static readonly float[] InPlaceMoments = { 0.3f, 0.8f, 1.02f, 1.3f, 1.75f };

    /// <summary>
    /// A move of the player's chosen and played to its end frame by frame, a picture at each of its moments (shares of its
    /// act: nought as it sets off, one as its blow lands, two as its body is home), each frame held to the checks.
    /// </summary>
    List<Image> InPlacePlay(BattleEngine b, string where, string move, bool pictures = true)
    {
        var images = new List<Image>();
        BackToTheMenu(b);
        if (b.HUD.MenuState != BattleMenuState.Main) { InPlaceWrong(where, "the menu never came"); return images; }
        // (nothing left to chance: it lands, plainly, and does no more than hit)
        (b.Random as BattleRandom)?.Force(RollKind.Accuracy, 0).Force(RollKind.Critical, 1).Force(RollKind.SideEffect, 99);
        // (both whole, and nobody asleep, away or poisoned from the move before)
        foreach (var p in new[] { b.PlayerPokemon, b.EnemyPokemon }) { p.CurrentHP = p.MaxHP; p.Status = StatusCondition.None; }
        b.PlayerPokemon.Moves.Clear();
        b.PlayerPokemon.Moves.Add(new Move(MoveDatabase.Get(move)!));
        // (one the rules would only refuse here is shown as its line would show it)
        var hand = ByHand(move) ? InPlaceByHand(b, move) : null;
        if (hand == null)
        {
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.SelectMove(0);
        }
        BodyAct act = null;
        EffectCue cue = null;
        float ends = float.MaxValue, waited = 0f;
        int next = 0, most = 0, frames = 0, outside = 0;
        float landed = -1f;
        string filmed = "nothing";
        for (int i = 0; i < 1500; i++)
        {
            // (nobody looks at the lines before it)
            if (act == null && cue == null) Skip(1 / 60.0, draws: i % 6 == 0);
            else if (!inPlaceQuick || i % 3 == 0) Frames(1);
            else Skip(1 / 60.0, draws: false);
            waited += 1 / 60f;
            hand?.Invoke();
            float now = b.Anim.Time;
            var land = game.BattleLand;
            if (land != null) act ??= land.Actor.ActOf(BattleSide.Player, now) is { } on && on.Move == move ? on : null;
            cue ??= b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Move && !c.Charging && c.FromSide == BattleSide.Player && c.Move == move);
            float share;
            if (act != null) (share, ends) = (now < act.Blow ? (now - act.Start) / (act.Blow - act.Start) : 1f + (now - act.Blow) / (act.Home - act.Blow), act.Home);
            // (a pose, or the stage: its cue's own time)
            else if (cue != null) (share, ends) = (cue.Age < 0.35f ? cue.Age / 0.35f : 1f + (cue.Age - 0.35f) / 0.9f, now + 1.2f - cue.Age);
            else
            {
                if (waited > 1.4f) { waited = 0f; Confirm(b); }
                continue;
            }
            frames++;
            if (land != null)
            {
                var renderer = game.BattleRenderer;
                most = Math.Max(most, renderer.LandQuads.Standing + renderer.LandQuads.Lying);
                if (landed < 0f && b.Anim[BattleSide.Enemy, 0].HitAge >= 0f)
                {
                    landed = now;
                    if (act != null && MathF.Abs(now - act.Blow) > 0.06f) InPlaceWrong(where, $"the damage lands {now - act.Blow:+0.00;-0.00} s from the body's blow");
                    if (act != null) InPlaceWrong(where, LandChecks.Arrives(land.Actor, act));
                }
                InPlaceWrongOnce(where, LandChecks.UnderTheGround(land.Frame, renderer.LandWorldFx));
                InPlaceWrongOnce(where, LandChecks.TooMuch(renderer.LandWorldFx, renderer.LandQuads.Lying));
                if (share is > 0.9f and < 1.1f) filmed = $"{land.Director.Kind} of {land.Director.Subject}";
                if (share is > 0.92f and < 1.25f && !InThePicture(land, land.Director.Subject)) outside++;
            }
            if (pictures && next < InPlaceMoments.Length && share >= InPlaceMoments[next]) { images.Add(LandImage()); next++; }
            if (now >= ends) break;
        }
        if (act == null && cue == null) InPlaceWrong(where, "the move never came");
        if (outside > 0) InPlaceWrong(where, $"a body is out of the picture for {outside} frames round the blow");
        if (act != null && game.BattleLand is { } ground)
        {
            InPlaceWrong(where, LandChecks.GoesSmoothly(ground.Actor, BattleSide.Player, act.Start, act.Home + 0.05f));
            InPlaceWrong(where, LandChecks.GoesSmoothly(ground.Actor, BattleSide.Enemy, act.Start, act.Home + 0.05f));
            Console.WriteLine($"  {where}: {act.Way}{(act.Way == ActWay.Call ? " " + act.Call : "")}, the blow {act.Blow - act.Start:0.00} s after it sets off and home at {act.Home - act.Start:0.00}, {ground.Frame.Length:0.0} m, {most} pieces at the most, filmed {filmed} at the blow");
        }
        else Console.WriteLine($"  {where}: {(game.BattleLand == null ? "the stage" : "a pose")}, {frames} frames, {most} pieces at the most");
        while (pictures && images.Count is > 0 and < 5) images.Add(LandImage());
        if (hand != null) b.HUD.MenuState = BattleMenuState.Main;
        // Long over: nothing hangs in the air
        BackToTheMenu(b);
        Skip(2.5);
        // (what a condition, a screen or a weather goes on drawing is meant to be there)
        bool quiet = !b.Anim.FieldLook.Any && b.Anim.Weather == BattleWeather.None && b.PlayerPokemon.Status == StatusCondition.None && b.EnemyPokemon.Status == StatusCondition.None
            && !b.Anim[BattleSide.Player, 0].Condition.Any && !b.Anim[BattleSide.Enemy, 0].Condition.Any;
        if (game.BattleLand is { } after) InPlaceWrong(where, LandChecks.LeftHanging(after.Frame, quiet ? game.BattleRenderer.LandWorldFx : new FxList(), game.BattleRenderer.LandThings));
        return images;
    }

    readonly HashSet<string> inPlaceSaid = new();

    void InPlaceWrongOnce(string where, string what)
    {
        if (what != null && inPlaceSaid.Add(where + what[..Math.Min(12, what.Length)])) InPlaceWrong(where, what);
    }

    /// <summary>Whether whoever the shot is of is in the picture the open renderer drew last, by their middles: both where it goes with an act or takes in the line.</summary>
    bool InThePicture(BattleLand land, LandSubject of)
    {
        var camera = game.OpenRenderer!.Camera;
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var body = land.Actor.Of(side, game.Battle!.Anim.Time);
            if (body.Hidden || body.Sunk > 0.6f || of is LandSubject.Own && side == BattleSide.Enemy || of is LandSubject.Foe && side == BattleSide.Player) continue;
            var at = land.Frame.World(body.Feet) + Vector3.UnitY * land.Actor.SizeOf(side).Tall * 0.5f;
            var on = Raylib.GetWorldToScreenEx(at, camera, 1600, 900);
            if (Vector3.Dot(at - camera.Position, camera.Target - camera.Position) <= 0f || on.X < 0 || on.X > 1600 || on.Y < 0 || on.Y > 900) return false;
        }
        return true;
    }

    /// <summary>Rows of small pictures with words before each.</summary>
    void InPlaceSheet(string name, List<(string Label, List<Image> Row)> rows, int w = 512, int h = 288)
    {
        const int bar = 30;
        int columns = rows.Max(r => r.Row.Count);
        if (columns == 0) return;
        var board = Raylib.GenImageColor(columns * (w + 6) + 6, rows.Count * (h + bar) + 6, new Color(24, 26, 34, 255));
        for (int r = 0; r < rows.Count; r++)
        {
            Raylib.ImageDrawText(ref board, rows[r].Label, 10, r * (h + bar) + 6, 20, Color.White);
            for (int c = 0; c < rows[r].Row.Count; c++)
            {
                var img = rows[r].Row[c];
                Raylib.ImageResize(ref img, w, h);
                Raylib.ImageDraw(ref board, img, new Rectangle(0, 0, w, h), new Rectangle(6 + c * (w + 6), r * (h + bar) + bar, w, h), Color.White);
                Raylib.UnloadImage(img);
            }
        }
        Save(board, name);
    }

    static string InPlaceName(string move) => "il_" + move.ToLowerInvariant().Replace(' ', '_').Replace("'", "");

    void InPlaceMoves(List<(string Name, LandSite Site, string Mine, string Foe)> sites, string[] moves)
    {
        var rows = moves.ToDictionary(m => m, _ => new List<(string, List<Image>)>());
        foreach (var (ground, site, mine, foe) in sites.Append(("the stage", sites[0].Site, sites[0].Mine, sites[0].Foe)))
        {
            game.BattlesOnTheLand = ground != "the stage";
            foreach (string move in moves)
            {
                if (!Wanted(InPlaceName(move))) continue;
                // (a battle to a move: what one leaves on the land is not the next one's)
                var b = InPlaceMeet(ground, site, mine, foe);
                if (b == null) { Console.WriteLine($"!! no battle on the {ground}"); break; }
                if (game.BattlesOnTheLand && game.BattleLand == null) { Console.WriteLine($"!! {ground}: the battle has its stage ({game.BattleLandSearch?.Fault})"); LandLeave(); break; }
                rows[move].Add(($"{move} on {(ground == "the stage" ? ground : "the " + ground)}: {mine}, {foe}", InPlacePlay(b, $"{move}, {ground}", move)));
                LandLeave();
            }
        }
        game.BattlesOnTheLand = true;
        foreach (string move in moves)
            if (rows[move].Count > 0) InPlaceSheet(InPlaceName(move), rows[move]);
        Console.WriteLine(inPlaceWrong == 0 ? $"  {moves.Length} moves, every check held" : $"!! {inPlaceWrong} checks failed");
    }

    /// <summary>Moves that fail in a battle's first turn or against one that does nothing.</summary>
    static readonly HashSet<string> NeedsMore = new() { "Last Resort", "Belch", "Splash", "Counter", "Mirror Coat", "Metal Burst", "Snore", "Sleep Talk", "Sucker Punch", "Dream Eater", "Spit Up", "Swallow", "Comeuppance", "Upper Hand", "Steel Roller", "Burn Up", "Double Shock", "Focus Punch" };

    /// <summary>A move played without the rules: its user sent off and its cue begun as its line would have them; what is returned is asked every frame.</summary>
    Action InPlaceByHand(BattleEngine b, string move)
    {
        var data = MoveDatabase.Get(move)!;
        var to = (data.Target is MoveTarget.User or MoveTarget.UserSide || OnOnesOwn.Contains(move)) && !LetGoAtTheFoe.Contains(move) ? BattleSide.Player : BattleSide.Enemy;
        var shown = new MoveShown(move, data.Type, data.Category, new Place(BattleSide.Player, 0), new Place(to, 0), false, false, false, false);
        float lead = b.MoveLead is { } ask ? ask(new BattleEvent[] { shown }).Seconds : 0f, begins = b.Anim.Time + lead;
        bool begun = false, hit = false;
        // (the menu shut meanwhile, or the camera is the menu's)
        b.HUD.MenuState = BattleMenuState.Message;
        return () =>
        {
            if (!begun && b.Anim.Time >= begins)
            {
                begun = true;
                b.Anim.Cue(new EffectCue { Kind = CueKind.Move, Move = move, Type = data.Type, Category = data.Category, FromSide = BattleSide.Player, ToSide = to, ZMove = data.Kind == MoveKind.ZMove, MaxMove = data.Kind is MoveKind.MaxMove or MoveKind.GMaxMove });
            }
            if (!hit && data.Category != MoveCategory.Status && b.Anim.Time >= begins + BattleAnimator.ImpactTime)
            {
                hit = true;
                b.Anim.Hit(BattleSide.Enemy, 0, 1f);
            }
        };
    }

    /// <summary>Moves after which the next is played in a battle of its own: whoever used one is not there, not free to choose, or not done with it.</summary>
    static readonly HashSet<string> LeavesSomething = new() { "U-turn", "Volt Switch", "Flip Turn", "Thrash", "Outrage", "Petal Dance", "Raging Fury", "Uproar", "Future Sight", "Dynamic Punch", "Water Pulse", "Rollout", "Ice Ball", "Hyper Beam", "Giga Impact", "Explosion", "Self-Destruct", "Final Gambit" };

    /// <summary>Moves on sheets of seven, a row to each: before, at and after its blow on the meadow, then the blow on every other ground and on the stage.</summary>
    void InPlaceBoards(List<(string Name, LandSite Site, string Mine, string Foe)> sites, string[] moves)
    {
        const int each = 7;
        int first = int.TryParse(Environment.GetEnvironmentVariable("INPLACE_FROM"), out int from) ? from : 0;
        for (int at = first; at < moves.Length; at += each)
        {
            var batch = moves.Skip(at).Take(each).ToArray();
            var pictures = batch.ToDictionary(m => m, _ => new List<Image>());
            // (a ground at a time, and one battle for as long as nothing of a move is left in it: the land is far to load)
            foreach (var (ground, site, mine, foe) in sites.Append(("the stage", sites[0].Site, sites[0].Mine, sites[0].Foe)))
            {
                game.BattlesOnTheLand = ground != "the stage";
                BattleEngine b = null;
                foreach (string move in batch)
                {
                    b ??= InPlaceMeet(ground, site, mine, foe);
                    if (b == null || game.BattlesOnTheLand && game.BattleLand == null) { Console.WriteLine($"!! no battle on the {ground}"); LandLeave(); break; }
                    var shots = InPlacePlay(b, $"{move}, {ground}", move);
                    for (int i = 0; i < shots.Count; i++)
                    {
                        var img = shots[i];
                        if (ground == sites[0].Name ? i is >= 1 and <= 3 : i == 2)
                        {
                            Raylib.ImageResize(ref img, 340, 191);
                            pictures[move].Add(img);
                        }
                        else Raylib.UnloadImage(img);
                    }
                    game.BattleLand?.Touch.Forget();
                    if (b.IsBattleOver || MoveDatabase.Get(move)!.Category == MoveCategory.Status || LeavesSomething.Contains(move) || OfAnotherKind(move))
                    {
                        LandLeave();
                        b = null;
                    }
                }
                if (b != null) LandLeave();
            }
            var rows = batch.Select(move =>
            {
                var data = MoveDatabase.Get(move)!;
                string way = $"{MoveStaging.WayOf(data, data.Target is MoveTarget.User or MoveTarget.UserSide)} {(data.Category == MoveCategory.Status ? MoveStaging.StageOf(move)?.Pose.ToString() ?? "" : MoveStaging.BlowOf(data))}";
                return ($"{move}: {way}   {string.Join(", ", sites.Select(s => s.Name))}, the stage", pictures[move]);
            }).ToList();
            InPlaceSheet($"il_board_{at / each:00}", rows, 340, 191);
        }
        game.BattlesOnTheLand = true;
        Console.WriteLine(inPlaceWrong == 0 ? $"  {moves.Length - first} moves, every check held" : $"!! {inPlaceWrong} checks failed");
    }

    void InPlaceBodies(LandSite site)
    {
        if (!Wanted("il0_bodies")) return;
        var rows = new List<(string, List<Image>)>();
        foreach (var (who, what) in new[] { ("Lucario", "two feet"), ("Lycanroc", "four"), ("Staraptor", "wings"), ("Seviper", "a serpent"), ("Gastly", "a floater"), ("Magikarp", "a fish on land"), ("Joltik", "the smallest"), ("Garganacl", "a large one") })
        {
            var b = InPlaceMeet("meadow", site, who, "Mudbray");
            rows.Add(($"{who}, {what}: Tackle", InPlacePlay(b, $"Tackle by {who}", "Tackle")));
            LandLeave();
        }
        InPlaceSheet("il0_bodies", rows);
    }

    /// <summary>A battle fought on a meadow, half a minute of it, both sides with a move of another way each turn.</summary>
    void InPlaceFilm(LandSite site)
    {
        LandTeam(LandMon("Lycanroc", 60, "Tackle"), LandMon("Fuecoco", 30));
        LandStand(site);
        Skip(0.5);
        FilmCommand(null!, new[] { "start", "il_film", "30" }, outDir, Console.WriteLine);
        Skip(0.8);
        var feet = game.OpenField!.Player.Pos;
        var way = Vector2.Normalize(site.Foe - site.Own);
        game.MeetWildAt(LandMon("Mudbray", 60, "Splash"), OpenPos.FromMetres(feet.MetresX + way.X, feet.MetresY, feet.MetresZ + way.Y));
        for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
        var b = game.Battle!;
        // (INPLACE_FILM names other turns: "mine/theirs, mine/theirs")
        var turns = (Environment.GetEnvironmentVariable("INPLACE_FILM") is { Length: > 0 } told ? told : "Tackle/Double Kick, Rock Slide/Dig, Body Slam/Earthquake, Flamethrower/Tackle, Crunch/Splash")
            .Split(", ").Select(t => (Mine: t.Split('/')[0], Theirs: t.Split('/')[1])).ToArray();
        (b.Random as BattleRandom)?.Force(RollKind.Accuracy, 0);
        for (int turn = 0; turn < turns.Length; turn++)
        {
            var (mine, theirs) = turns[turn];
            for (int i = 0; i < 80 && !b.IsBattleOver && b.HUD.MenuState != BattleMenuState.Main; i++) { Skip(0.45); if (b.HUD.MenuState != BattleMenuState.Main && i % 2 == 1) Confirm(b); }
            if (b.HUD.MenuState != BattleMenuState.Main) break;
            Skip(0.35);
            foreach (var (p, move) in new[] { (b.PlayerPokemon, mine), (b.EnemyPokemon, theirs) })
            {
                p.CurrentHP = Math.Max(p.CurrentHP, p.MaxHP / 2);
                p.Moves.Clear();
                p.Moves.Add(new Move(MoveDatabase.Get(move)!));
            }
            if (turn == turns.Length - 1) b.EnemyPokemon.CurrentHP = 1;
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.SelectMove(0);
        }
        for (int i = 0; i < 40 && game.State == GameState.Battle; i++) { Skip(0.45); if (game.State == GameState.Battle && i % 2 == 1) Confirm(b); }
        for (int i = 0; i < 300 && game.State != GameState.Overworld; i++) Skip(1 / 60.0);
        Skip(1);
        EndFilm(Console.WriteLine);
    }

    void InPlaceTrails(List<(string Name, LandSite Site, string Mine, string Foe)> sites)
    {
        if (!Wanted("il1_trails")) return;
        var rows = new List<(string, List<Image>)>();
        foreach (var (ground, site, mine, foe) in sites)
        {
            var row = new List<Image>();
            foreach (string move in new[] { "Tackle", "Dig", "Flamethrower", "Rock Slide", "Earthquake" })
            {
                var b = InPlaceMeet(ground, site, mine, foe);
                if (b == null) break;
                InPlacePlay(b, $"{move}, {ground}, its traces", move, pictures: false);
                game.BattleRenderer.LandShot = BattleLandShot.Side;
                Frames(2);
                row.Add(LandImage());
                game.BattleRenderer.LandShot = BattleLandShot.Directed;
                LandLeave();
            }
            rows.Add(($"what is left on the {ground} once it is over: Tackle, Dig, Flamethrower, Rock Slide, Earthquake", row));
        }
        InPlaceSheet("il1_trails", rows);
    }
}
