using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 50 · IP12: every battle of the regions, on the land

    /// <summary>
    /// Plan 50 · IP12 (not part of <c>all</c>; nothing in the game draws a battle on the land yet): every kind of battle the open regions have,
    /// looked at on Paldea's land. <c>lx10_max_*</c> a giant's own Max and G-Max Moves, <c>lx20_wild_pair</c>, <c>lx21_horde</c>,
    /// <c>lx22_call</c> two wild ones, five, and one that calls; <c>lx30_two_trainers</c>, <c>lx31_one_with_two</c>,
    /// <c>lx32_partner</c> the trainers' doubles; <c>lx40_script_*</c> what a script brings (out of nowhere, standing on the map, staged, a
    /// Titan); <c>lx50_raid</c> a crystal's raid; <c>lx60_onlookers_*</c> a street and a herd; <c>lx70_met_*</c> a rival and a Leader
    /// where they stand, <c>lx71_mounted</c> and <c>lx72_cycling</c>; <c>lx80_giants</c> two on a side. <c>EVERY_PART=max|wilds|trainers|script|raid|onlookers|met|giants</c>
    /// runs some. It prints what the finder gave and holds every picture to a few checks (everybody in the menu's, nobody's feet off the
    /// land, the camera over it); a line that begins with <c>!!</c> is one that failed.
    /// </summary>
    public void LandEveryMode()
    {
        engine.NewGameRegion = "Paldea";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        Frames(5);
        landMap = engine.OpenMapNamed("Paldea");
        if (landMap == null) { Console.WriteLine("!! no open map called Paldea"); return; }
        // (EVERY_STAGE=1: the same battles on today's stage, to tell a fault of the land's from one of the harness's)
        game.BattlesOnTheLand = Environment.GetEnvironmentVariable("EVERY_STAGE") != "1";
        string parts = Environment.GetEnvironmentVariable("EVERY_PART") ?? "";
        bool Part(string name) => parts == "" || parts.Split(',').Contains(name);
        if (Part("max") || Part("wilds") || Part("script") || Part("raid") || Part("giants") || Part("onlookers") || Part("met")) lastSite = FindLand("meadow", 9f, 12f, (0f, 0.05f), wet: false);
        if (Part("max")) EveryMax();
        if (Part("wilds")) EveryWild();
        if (Part("trainers")) EveryTrainers();
        if (Part("script")) EveryScript();
        if (Part("raid")) EveryRaid();
        if (Part("onlookers")) EveryOnlooker();
        if (Part("met")) EveryMet();
        if (Part("giants")) EveryGiants();
        Console.WriteLine(lastWrong == 0 ? "  every check held" : $"!! {lastWrong} checks failed");
    }

    // ------------------------------------------------------------------ what every picture is held to

    void EveryChecks(string name, BattleEngine b, bool menu)
    {
        if (game.BattleLand is not { } on) { LastWrong($"{name} has its stage ({game.BattleLandSearch?.Fault.ToString() ?? "never asked"})"); return; }
        var cam = game.OpenRenderer!.Camera;
        Console.WriteLine($"  {name}: {on.Place.Length:0.0} m, half width {on.Place.HalfWidth:0.0}, {on.Ranks.Count(BattleSide.Player)} against {on.Ranks.Count(BattleSide.Enemy)}, slid {on.Place.Slid:0.0}; filmed {on.Director.Kind} of {on.Director.Subject} from ({cam.Position.X:0.0}, {cam.Position.Y:0.0}, {cam.Position.Z:0.0}); {game.BattleRenderer.LandQuads} quads, {game.BattleRenderer.LandThings.Count} solids");
        if (landMap.Ground.Footing(cam.Position.X, cam.Position.Z, cam.Position.Y + 30, cam.Position.Y - 0.2) is { } over && over.Y > cam.Position.Y) LastWrong($"{name}: the camera is under the ground");
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            for (int slot = 0; slot < on.Ranks.Count(side) && slot < b.Anim.SlotsOf(side); slot++)
            {
                if (!b.Anim[side, slot].Present) continue;
                var feet = game.BattleRenderer.LandFeet(side, slot);
                float land = on.Frame.Height(feet.X, feet.Z);
                if (!on.Place.Afloat && feet.Y < land - 0.25f) LastWrong($"{name}: {side} {slot} is {land - feet.Y:0.0} m under the land");
                if (!menu) continue;
                if (MathF.Abs(feet.Y - land) > 0.3f && !on.Place.Afloat) LastWrong($"{name}: {side} {slot} stands {feet.Y - land:0.0} m off the land at the menu");
                var seen = Raylib.GetWorldToScreenEx(feet + Vector3.UnitY * 0.4f, cam, 1920, 1080);
                if (seen.X is < 30 or > 1890 || seen.Y is < 20 or > 830) LastWrong($"{name}: {side} {slot} is at ({seen.X:0}, {seen.Y:0}), out of the menu's picture or under its box");
            }
    }

    List<Image> EveryMenu(string name, BattleEngine b)
    {
        BackToTheMenu(b);
        EveryWhole(b);
        Skip(1);
        ShootLand(name + "_menu", b);
        EveryChecks(name + " menu", b, menu: true);
        return new List<Image> { LandImage(), LastFrom(BattleLandShot.Side) };
    }

    static void EveryWhole(BattleEngine b)
    {
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            for (int slot = 0; slot < b.Anim.SlotsOf(side); slot++)
                if (b.Anim[side, slot].Present && b.Anim[side, slot].Shown is { IsFainted: false } p)
                {
                    p.CurrentHP = p.MaxHP;
                    foreach (var m in p.Moves) m.CurrentPP = m.MaxPP;
                }
        LastSee(b);
    }

    /// <summary>The way in, at so many of its moments.</summary>
    List<Image> EveryWayIn(int count = 5)
    {
        var row = new List<Image>();
        float step = 1f / count;
        for (int i = 0; i < 1800 && game.State != GameState.Battle; i++)
        {
            Frames(1);
            if (game.LandWay is { On: true } way && way.Share >= step * (row.Count + 0.5f) && row.Count < count) row.Add(LandImage());
        }
        if (row.Count == 0) Console.WriteLine("  (its way in has a curtain)");
        return row;
    }

    /// <summary>A turn chosen (a move and its target's card for each place asked) and run to the ages of a cue of one of its moves.</summary>
    List<Image> EveryTurn(string name, BattleEngine b, (int Move, int Target)[] chosen, string look, float[] ages, Action arm = null, bool blow = false, int tries = 3)
    {
        var row = new List<Image>();
        BackToTheMenu(b);
        EveryWhole(b);
        foreach (var (move, target) in chosen)
        {
            if (b.HUD.MenuState != BattleMenuState.Main) break;
            b.SelectMainMenuOption(0);
            Skip(0.1);
            arm?.Invoke();
            b.SelectMove(move);
            // (somebody else has come in who knows no second move)
            if (b.HUD.MenuState == BattleMenuState.Moves) b.SelectMove(0);
            Skip(0.1);
            if (b.HUD.MenuState == BattleMenuState.SelectTarget) b.SelectTarget(target);
            if (b.HUD.MenuState == BattleMenuState.SelectTarget) b.SelectTarget(0);
            Skip(0.1);
        }
        EffectCue cue = null;
        for (int i = 0; i < 3000 && cue == null && !b.IsBattleOver; i++)
        {
            cue = b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Move && !c.Charging && c.Move == look && c.Age < 0.1f);
            if (cue != null) break;
            // (whoever goes there is seen on the way)
            if (blow && game.BattleLand is { } on && on.Ranks.Pairs.Select(p => p.Actor.Staged(b.Anim.Time)).FirstOrDefault(a => a != null && a.Move == look && b.Anim.Time > a.Start + 0.35f) is { } act && row.Count == 0) row.Add(LandImage());
            if (i % 60 == 59) { if (b.HUD.MenuState == BattleMenuState.Main) break; Confirm(b); }
            Skip(1 / 60.0);
        }
        // (somebody flinched, or was paralysed: another turn)
        if (cue == null && tries > 1 && !b.IsBattleOver) return EveryTurn(name, b, chosen, look, ages, arm, blow, tries - 1);
        if (cue == null) { LastWrong($"{name}: {look} never came ({b.HUD.MenuState}, hold {b.MoveHold:0.0}, \"{b.CurrentMessage}\")"); return row; }
        foreach (float at in ages)
        {
            while (cue.Age < at && b.Anim.Cues.Contains(cue)) Skip(1 / 60.0);
            row.Add(LandImage());
            EveryChecks($"{name} {look} {at:0.00}", b, menu: false);
        }
        return row;
    }

    // ------------------------------------------------------------------ a giant's own Max Moves

    void EveryMax()
    {
        LastBag("Dynamax Band");
        var ages = new[] { 0.12f, 0.24f, 0.34f, 0.46f, 0.7f, 1.05f };
        var rows = new List<(string, List<Image>)>();
        foreach (var (mine, gmax, move) in new[]
        {
            ("Lycanroc", false, "Tackle"), ("Lycanroc", false, "Rock Slide"), ("Skeledirge", false, "Flamethrower"), ("Lucario", false, "Close Combat"), ("Mudsdale", false, "Earthquake"), ("Floatzel", false, "Surf"),
            ("Charizard", true, "Flamethrower"), ("Venusaur", true, "Energy Ball"), ("Blastoise", true, "Surf"), ("Snorlax", true, "Body Slam"), ("Gengar", true, "Shadow Ball"), ("Coalossal", true, "Rock Slide"), ("Inteleon", true, "Surf"), ("Lapras", true, "Ice Beam")
        })
        {
            string name = $"lx10_max_{mine.ToLowerInvariant()}_{move.ToLowerInvariant().Replace(' ', '_')}";
            if (!Wanted(name)) continue;
            LandTeamGmax = gmax;
            var b = LastMeet(mine, "Mudbray", new[] { move }, level: 40, foeLevel: 100);
            BackToTheMenu(b);
            LastSee(b);
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.ToggleLaterMechanic();
            b.SelectMove(0);
            EffectCue cue = null;
            for (int i = 0; i < 2400 && cue == null; i++)
            {
                cue = b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Move && c.MaxMove && c.FromSide == BattleSide.Player);
                if (cue != null) break;
                if (i % 60 == 59) Confirm(b);
                Skip(1 / 60.0);
            }
            if (cue == null) { LastWrong($"{name}: no Max Move came"); LandLeave(); continue; }
            var row = new List<Image>();
            foreach (float at in ages)
            {
                while (cue.Age < at && b.Anim.Cues.Contains(cue)) Skip(1 / 60.0);
                row.Add(LandImage());
                LastTellShot($"{cue.Move} {at:0.00}", b);
                if (at == 0.46f && Wanted(name + "_whole")) Shot(name + "_whole");
            }
            rows.Add(($"{mine}'s {cue.Move} on a Mudbray at 0.12, 0.24, 0.34, 0.46, 0.7 and 1.05 s", row));
            LandLeave();
        }
        LandTeamGmax = false;
        LastBag();
        for (int at = 0; at < rows.Count; at += 5) InPlaceSheet($"lx10_max_{at / 5:00}", rows.Skip(at).Take(5).ToList(), 640, 360);
    }

    // ------------------------------------------------------------------ wild ones

    BattleEngine EveryMeet(Pokemon[] team, Pokemon wild, Pokemon second = null, List<Pokemon> horde = null, bool calls = false)
    {
        LandTeam(team);
        LandStand(lastSite);
        var feet = game.OpenField!.Player.Pos;
        var way = Vector2.Normalize(lastSite.Foe - lastSite.Own);
        game.MeetWildAt(wild, OpenPos.FromMetres(feet.MetresX + way.X * 2, feet.MetresY, feet.MetresZ + way.Y * 2), second, horde, calls);
        return null;
    }

    static readonly float[] EveryAges = { 0.1f, 0.37f, 0.75f };

    void EveryWild()
    {
        if (Wanted("lx20_wild_pair"))
        {
            EveryMeet(new[] { LandMon("Lycanroc", 70, "Crunch", "Rock Slide"), LandMon("Mudsdale", 70, "Earthquake", "Stomp"), LandMon("Pikachu", 30, "Thunderbolt") },
                LandMon("Garganacl", 60, "Salt Cure", "Stone Edge"), LandMon("Snorlax", 60, "Body Slam"));
            var rows = new List<(string, List<Image>)> { ("two wild ones met: the way in", EveryWayIn()) };
            var b = game.Battle!;
            rows.Add(("the menu, from the side", EveryMenu("lx20_wild_pair", b)));
            rows.Add(("Crunch on the first and on the second: on its way, 0.1, 0.37, 0.75 s", EveryTurn("lx20", b, new[] { (0, 0), (1, 1) }, "Crunch", EveryAges, blow: true)));
            rows[^1].Item2.AddRange(EveryTurn("lx20", b, new[] { (0, 1), (1, 1) }, "Crunch", EveryAges, blow: true));
            rows.Add(("Rock Slide on both, Earthquake on everybody else", EveryTurn("lx20", b, new[] { (1, 0), (0, 0) }, "Rock Slide", EveryAges)));
            rows[^1].Item2.AddRange(EveryTurn("lx20", b, new[] { (1, 0), (0, 0) }, "Earthquake", EveryAges));
            rows.Add(("a wild one's Body Slam and Salt Cure", EveryTurn("lx20", b, new[] { (0, 0), (1, 0) }, "Body Slam", EveryAges, blow: true)));
            rows[^1].Item2.AddRange(EveryTurn("lx20", b, new[] { (0, 0), (1, 0) }, "Salt Cure", EveryAges));
            InPlaceSheet("lx20_wild_pair", rows, 560, 315);
            // One falls, and the other fights on
            BackToTheMenu(b);
            EveryWhole(b);
            b.Anim[BattleSide.Enemy, 1].Shown!.CurrentHP = 1;
            var falls = new List<Image>();
            foreach (int move in new[] { 0, 0 })
            {
                if (b.HUD.MenuState != BattleMenuState.Main) continue;
                b.SelectMainMenuOption(0); Skip(0.1); b.SelectMove(move); Skip(0.1);
                if (b.HUD.MenuState == BattleMenuState.Moves) b.SelectMove(0);
                // (the cards have the foe's second first)
                if (b.HUD.MenuState == BattleMenuState.SelectTarget) b.SelectTarget(0);
                Skip(0.1);
            }
            for (int i = 0; i < 2400 && b.Anim[BattleSide.Enemy, 1].FaintAge < 0.4f; i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            falls.Add(LandImage());
            EveryChecks("lx20 one falls", b, false);
            BackToTheMenu(b);
            Skip(0.5);
            falls.Add(LandImage());
            EveryWhole(b);
            if (!b.IsBattleOver) b.SelectSwitch(2);
            for (int i = 0; i < 2400 && !b.IsBattleOver && b.Anim[BattleSide.Player, 0].SendOutAge < 0.35f; i++) { if (b.HUD.MenuState == BattleMenuState.Main) { b.SelectMainMenuOption(0); Skip(0.1); b.SelectMove(1); Skip(0.1); if (b.HUD.MenuState == BattleMenuState.SelectTarget) b.SelectTarget(0); } else if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            falls.Add(LandImage());
            BackToTheMenu(b);
            Skip(0.5);
            falls.Add(LandImage());
            InPlaceSheet("lx20b_falls", new() { ("the second falls; the menu with one left; a Pikachu sent in beside the Mudsdale, and the menu", falls) }, 640, 360);
            LandLeave();
        }
        if (Wanted("lx21_horde"))
        {
            var horde = Enumerable.Range(0, 5).Select(i => LandMon("Lechonk", 80, "Tackle", "Tackle")).ToList();
            EveryMeet(new[] { LandMon("Lycanroc", 80, "Crunch", "Rock Slide") }, horde[0], horde: horde);
            var rows = new List<(string, List<Image>)> { ("five Lechonk met: the way in", EveryWayIn()) };
            var b = game.Battle!;
            rows.Add(("the menu, from the side", EveryMenu("lx21_horde", b)));
            rows.Add(("Crunch on the fifth, Rock Slide on all", EveryTurn("lx21", b, new[] { (0, 4) }, "Crunch", EveryAges, blow: true)));
            rows[^1].Item2.AddRange(EveryTurn("lx21", b, new[] { (1, 0) }, "Rock Slide", EveryAges));
            rows.Add(("one of theirs", EveryTurn("lx21", b, new[] { (0, 2) }, "Tackle", EveryAges, blow: true)));
            InPlaceSheet("lx21_horde", rows, 560, 315);
            LandLeave();
        }
        if (Wanted("lx22_call"))
        {
            EveryMeet(new[] { LandMon("Lycanroc", 80, "Crunch", "Splash") }, LandMon("Mudbray", 80, "Splash"), calls: true);
            var rows = new List<(string, List<Image>)> { ("one that calls: the way in", EveryWayIn()) };
            var b = game.Battle!;
            var row = EveryMenu("lx22_call", b);
            (b.Random as BattleRandom)?.Force(RollKind.Call, 0);
            bool came = false;
            for (int turn = 0; turn < 8 && !came && !b.IsBattleOver; turn++)
            {
                BackToTheMenu(b);
                EveryWhole(b);
                if (b.HUD.MenuState != BattleMenuState.Main) break;
                b.SelectMainMenuOption(0); Skip(0.1); b.SelectMove(1);
                for (int i = 0; i < 1200 && b.HUD.MenuState != BattleMenuState.Main; i++)
                {
                    if (b.Anim[BattleSide.Enemy, 1].ArriveAge is >= 0.05f) { came = true; break; }
                    if (i % 60 == 59) Confirm(b);
                    Skip(1 / 60.0);
                }
            }
            if (!came) LastWrong("nobody answered the call");
            else
            {
                foreach (float at in new[] { 0.2f, 0.45f }) { while (b.Anim[BattleSide.Enemy, 1].ArriveAge is >= 0f and var age && age < at) Skip(1 / 60.0); row.Add(LandImage()); }
                row.AddRange(EveryMenu("lx22_call_answered", b));
            }
            rows.Add(("the menu, from the side; its ally at 0.2 and 0.45 s; the two", row));
            InPlaceSheet("lx22_call", rows, 560, 315);
            LandLeave();
        }
    }

    // ------------------------------------------------------------------ trainers

    BattleEngine EveryTrainer(string[] keys, Pokemon[] team, Action<Trainer[]> made, Trainer partner, out List<Image> wayIn)
    {
        var people = keys.Select(k => landMap.People.First(p => p.Key == k)).ToArray();
        LandTeam(team);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        var person = people[0];
        double yaw = OpenYaw.Radians(person.Yaw), x = person.Pos.MetresX + Math.Sin(yaw) * 2, z = person.Pos.MetresZ + Math.Cos(yaw) * 2;
        double y = landMap.Ground.Footing(x, z, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY;
        PutInLab(landMap, OpenPos.FromMetres(x, y, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
        // (the second of two comes up beside the first, as their walk up leaves them)
        OpenPos? was = null;
        if (people.Length > 1)
        {
            was = people[1].Pos;
            double bx = person.Pos.MetresX + Math.Cos(yaw) * 1.3, bz = person.Pos.MetresZ - Math.Sin(yaw) * 1.3;
            people[1].PutAt(OpenPos.FromMetres(bx, landMap.Ground.Footing(bx, bz, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY, bz), person.Yaw);
        }
        var npcs = people.Select(p => engine.NpcOf(landMap, p)).ToArray();
        var before = npcs.Select(n => n.TrainerData!).ToArray();
        var theirs = before.Select(t => t.Copied()).ToArray();
        made(theirs);
        for (int i = 0; i < npcs.Length; i++) npcs[i].TrainerData = theirs[i];
        game.StartTrainerBattle(npcs[0], npcs.Length > 1 ? npcs[1] : null, partner);
        wayIn = EveryWayIn();
        for (int i = 0; i < npcs.Length; i++) npcs[i].TrainerData = before[i];
        if (was is { } back) people[1].PutAt(back, people[1].Yaw);
        return game.Battle!;
    }

    static Trainer EveryOf(string id)
    {
        var t = new Trainer();
        TrainerDatabase.Fill(t, TrainerDatabase.Get(id)!);
        return t;
    }

    static void EveryTeam(Trainer t, params Pokemon[] team)
    {
        t.Party.Clear();
        foreach (var p in team) t.Party.Add(p);
    }

    void EveryTrainers()
    {
        var mine = new[] { LandMon("Lycanroc", 80, "Crunch", "Rock Slide"), LandMon("Ampharos", 80, "Thunderbolt", "Quick Attack"), LandMon("Fuecoco", 30) };
        if (Wanted("lx30_two_trainers"))
        {
            var b = EveryTrainer(new[] { "student_lucia", "student_iris" }, mine, t => { EveryTeam(t[0], LandMon("Mudbray", 80, "Stomp"), LandMon("Tauros", 80, "Body Slam")); EveryTeam(t[1], LandMon("Houndoom", 80, "Flamethrower")); }, null, out var wayIn);
            var rows = new List<(string, List<Image>)> { ("two trainers: the way in", wayIn) };
            rows.Add(("their Pokémon sent out, the player's two, the menu, from the side", EverySendOuts(b)));
            rows[^1].Item2.AddRange(EveryMenu("lx30_two_trainers", b));
            rows.Add(("Thunderbolt and Crunch across the line", EveryTurn("lx30", b, new[] { (0, 1), (0, 0) }, "Thunderbolt", EveryAges)));
            rows[^1].Item2.AddRange(EveryTurn("lx30", b, new[] { (0, 1), (0, 0) }, "Crunch", EveryAges, blow: true));
            InPlaceSheet("lx30_two_trainers", rows, 560, 315);
            LandLeave();
        }
        if (Wanted("lx31_one_with_two"))
        {
            var b = EveryTrainer(new[] { "student_lucia" }, mine, t => { t[0].DoubleBattle = true; EveryTeam(t[0], LandMon("Mudbray", 80, "Stomp"), LandMon("Garchomp", 80, "Dragon Claw")); }, null, out var wayIn);
            var rows = new List<(string, List<Image>)> { ("one trainer with two: the way in", wayIn) };
            rows.Add(("sent out, the menu, from the side", EverySendOuts(b)));
            rows[^1].Item2.AddRange(EveryMenu("lx31_one_with_two", b));
            InPlaceSheet("lx31_one_with_two", rows, 560, 315);
            // And won: the way out
            BackToTheMenu(b);
            LandLeave();
        }
        if (Wanted("lx32_partner"))
        {
            var partner = EveryOf("paldea_mochi_kieran_1");
            EveryTeam(partner, LandMon("Poliwrath", 80, "Liquidation"), LandMon("Yanma", 60));
            var b = EveryTrainer(new[] { "student_lucia", "student_iris" }, mine, t => { EveryTeam(t[0], LandMon("Mudbray", 80, "Stomp")); EveryTeam(t[1], LandMon("Houndoom", 80, "Flamethrower")); }, partner, out var wayIn);
            var rows = new List<(string, List<Image>)> { ("beside a partner, against two: the way in", wayIn) };
            rows.Add(("sent out, the menu, from the side", EverySendOuts(b)));
            rows[^1].Item2.AddRange(EveryMenu("lx32_partner", b));
            rows.Add(("the partner's own move, and one on the partner's Pokémon", EveryTurn("lx32", b, new[] { (0, 0) }, "Liquidation", EveryAges, blow: true)));
            InPlaceSheet("lx32_partner", rows, 560, 315);
            LandLeave();
        }
    }

    /// <summary>Each side's Pokémon as they come out of their balls.</summary>
    List<Image> EverySendOuts(BattleEngine b)
    {
        var row = new List<Image>();
        foreach (var (side, slot) in new[] { (BattleSide.Enemy, 0), (BattleSide.Enemy, 1), (BattleSide.Player, 0), (BattleSide.Player, 1) })
        {
            for (int i = 0; i < 900 && !(b.Anim[side, slot].SendOutAge is >= 0.25f and < 0.6f) && b.HUD.MenuState != BattleMenuState.Main; i++) { if (i % 90 == 89) Confirm(b); Skip(1 / 60.0); }
            if (b.Anim[side, slot].SendOutAge is >= 0.25f and < 0.6f && row.Count < 4) row.Add(LandImage());
        }
        return row;
    }

    // ------------------------------------------------------------------ what a script brings

    void EveryScript()
    {
        var rows = new List<(string, List<Image>)>();
        void One(string name, string label, Pokemon wild, BattleTerms terms = null, TotemAura titan = null, string person = null)
        {
            if (!Wanted(name)) return;
            LandTeam(LandMon("Lycanroc", 60, "Crunch", "Rock Slide"), LandMon("Fuecoco", 30));
            LandStand(lastSite);
            if (person != null)
            {
                var stands = landMap.People.FirstOrDefault(p => p.Key == person);
                if (stands == null) { LastWrong($"{name}: nobody called {person}"); return; }
                double yaw = OpenYaw.Radians(stands.Yaw), x = stands.Pos.MetresX + Math.Sin(yaw) * 3, z = stands.Pos.MetresZ + Math.Cos(yaw) * 3;
                PutInLab(landMap, OpenPos.FromMetres(x, landMap.Ground.Footing(x, z, stands.Pos.MetresY + 2, stands.Pos.MetresY - 2)?.Y ?? stands.Pos.MetresY, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
                stands.Present = true;
                Frames(3);
            }
            var row = new List<Image> { LandImage() };
            game.ScriptsWildBattle(wild, terms, titan);
            row.AddRange(EveryWayIn(3));
            var b = game.Battle!;
            row.AddRange(EveryMenu(name, b));
            rows.Add((label + ": before it, the way in, the menu, from the side", row));
            if (terms is { Staged: true }) row.AddRange(EveryTurn(name, b, new[] { (0, 0) }, "Crunch", new[] { 0.37f }));
            LandLeave();
        }
        One("lx40_script_nowhere", "a Suicune out of nowhere", LandMon("Suicune", 70, "Surf"));
        One("lx41_script_staged", "a staged Zacian", LandMon("Zacian", 70, "Play Rough"), new BattleTerms(HideLevel: true, Untouchable: true, Passive: true, EndAfterTurns: 3));
        foreach (var titan in landMap.People.Where(p => p.Species is { } s && PokemonDatabase.Get(s) != null && p.Size > 1.2).Take(2))
            One("lx42_script_titan", $"the Titan {titan.Species} where it stands", LandMon(titan.Species!, 45, "Rock Slide"), titan: new TotemAura(new[] { StatType.Defense }, Titan: true), person: titan.Key);
        if (rows.Count > 0) InPlaceSheet("lx40_script", rows, 560, 315);
    }

    // ------------------------------------------------------------------ a raid

    void EveryRaid()
    {
        if (!Wanted("lx50_raid")) return;
        LandTeam(LandMon("Lycanroc", 60, "Crunch", "Rock Slide"));
        LandStand(lastSite);
        var tera = TeraType.Of(PokemonType.Dragon);
        var boss = LandMon("Baxcalibur", 52, "Icicle Crash");
        boss.TeraType = tera;
        var students = Raids.Allies(Raids.Crystal("glaseado_1")!, 3, 1, 50, Raids.Paldea);
        game.StartRaid(boss, new RaidTerms(4, students, Tera: tera));
        var rows = new List<(string, List<Image>)> { ("a crystal's raid: the way in", EveryWayIn()) };
        var b = game.Battle!;
        rows.Add(("the menu, from the side", EveryMenu("lx50_raid", b)));
        rows.Add(("the player's Crunch, and the boss's Icicle Crash", EveryTurn("lx50", b, new[] { (0, 0) }, "Crunch", EveryAges, blow: true)));
        rows[^1].Item2.AddRange(EveryTurn("lx50", b, new[] { (0, 0) }, "Icicle Crash", EveryAges));
        InPlaceSheet("lx50_raid", rows, 560, 315);
        LandLeave();
    }

    // ------------------------------------------------------------------ who else is about

    void EveryOnlooker()
    {
        var rows = new List<(string, List<Image>)>();
        void At(string name, string label, Action stands)
        {
            LandTeam(LandMon("Lycanroc", 40, "Crunch"));
            stands();
            Skip(1);
            var row = new List<Image> { LandImage() };
            var feet = game.OpenField!.Player.Pos;
            double yaw = OpenYaw.Radians(game.OpenField.Player.Yaw);
            game.MeetWildAt(LandMon("Lechonk", 40, "Splash"), OpenPos.FromMetres(feet.MetresX + Math.Sin(yaw) * 1.5, feet.MetresY, feet.MetresZ + Math.Cos(yaw) * 1.5));
            row.AddRange(EveryWayIn(3));
            row.AddRange(EveryMenu(name, game.Battle!));
            var b = game.Battle!;
            b.EnemyPokemon.CurrentHP = 1;
            UntilTheCue(b, 0, 0.5f);
            for (int i = 0; i < 40 && game.State == GameState.Battle && !(game.LandWay.On); i++) { Skip(0.3); if (!game.LandWay.On && game.State == GameState.Battle) Confirm(b); }
            for (int i = 0; i < 200 && game.LandWay is { On: true, Share: < 0.5f }; i++) Frames(1);
            row.Add(LandImage());
            for (int i = 0; i < 400 && game.State != GameState.Overworld; i++) Frames(1);
            Frames(5);
            row.Add(LandImage());
            rows.Add((label + ": before, the way in, the menu, from the side, the way out, after", row));
            LandLeave();
        }
        if (Wanted("lx60_onlookers_street")) At("lx60_onlookers_street", "a street", () =>
        {
            var m = landMap.Marker("mesagoza_plaza") ?? landMap.Markers.First(k => (landMap.AreaAt(k.Pos)?.Key ?? "").Contains("mesagoza"));
            PutInLab(landMap, m.Pos, OpenYaw.Radians(m.Yaw) * 180 / Math.PI, OpenYaw.Radians(m.Yaw) * 180 / Math.PI);
        });
        if (Wanted("lx61_onlookers_herd")) At("lx61_onlookers_herd", "a herd", () =>
        {
            LandStand(lastSite);
            var field = game.OpenField!;
            var zone = landMap.Zones.First(o => !o.Water && o.Name.Length > 0 && o.Slots.Count > 0);
            for (int i = 0; i < OpenWildField.Grace; i++) game.OpenWild!.Step(field, false);
            var feet = field.Player.Pos;
            for (int i = 0; i < 6; i++)
            {
                double a = i * 1.05, far = 2.5 + i % 3 * 1.8, x = feet.MetresX + Math.Cos(a) * far, z = feet.MetresZ + Math.Sin(a) * far;
                game.OpenWild!.Put(landMap, zone, zone.Slots[i % zone.Slots.Count], 12, OpenPos.FromMetres(x, landMap.Ground.Footing(x, z, feet.MetresY + 2, feet.MetresY - 2)?.Y ?? feet.MetresY, z), OpenYaw.West);
            }
        });
        if (rows.Count > 0) InPlaceSheet("lx60_onlookers", rows, 560, 315);
    }

    // ------------------------------------------------------------------ a rival, a Leader, and riding

    void EveryMet()
    {
        var rows = new List<(string, List<Image>)>();
        foreach (var (name, id, label) in new[] { ("lx70_met_rival", TrainerDatabase.Get("paldea_nemona_1") != null ? "paldea_nemona_1" : "galar_hop_1a", "a rival outdoors"), ("lx70_met_leader", "leader_roark", "a Leader outdoors") })
        {
            if (!Wanted(name)) continue;
            if (TrainerDatabase.Get(id) == null) { LastWrong($"no trainer {id}"); continue; }
            var person = landMap.People.First(p => p.Key == "student_lucia");
            var npc = engine.NpcOf(landMap, person);
            var was = npc.TrainerData;
            LandTeam(LandMon("Lycanroc", 40, "Crunch"), LandMon("Fuecoco", 30));
            engine.Settings.TimeOfDay = TimeOfDay.Day;
            engine.ApplySettings(window: false);
            double yaw = OpenYaw.Radians(person.Yaw), x = person.Pos.MetresX + Math.Sin(yaw) * 2, z = person.Pos.MetresZ + Math.Cos(yaw) * 2;
            PutInLab(landMap, OpenPos.FromMetres(x, landMap.Ground.Footing(x, z, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
            npc.TrainerData = EveryOf(id);
            game.StartTrainerBattle(npc);
            var row = EveryWayIn(3);
            for (int i = 0; i < 1800 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
            npc.TrainerData = was;
            Skip(0.7);
            row.Add(LandImage());
            row.AddRange(EverySendOuts(game.Battle!));
            row.AddRange(EveryMenu(name, game.Battle!));
            rows.Add((label + ": the way in, their line, the send-outs, the menu, from the side", row));
            LandLeave();
        }
        if (Wanted("lx71_mounted"))
        {
            LandTeam(LandMon("Lycanroc", 40, "Crunch"));
            LandStand(lastSite);
            game.Story.SetVar(MountRules.MountVariable, MountRules.Koraidon);
            if (!game.ToggleMount()) LastWrong("the mount refused: " + game.WhyNotMount);
            Skip(1);
            var row = new List<Image> { LandImage() };
            var feet = game.OpenField!.Player.Pos;
            var way = Vector2.Normalize(lastSite.Foe - lastSite.Own);
            game.MeetWildAt(LandMon("Lechonk", 40, "Splash"), OpenPos.FromMetres(feet.MetresX + way.X * 2, feet.MetresY, feet.MetresZ + way.Y * 2));
            row.AddRange(EveryWayIn(5));
            row.AddRange(EveryMenu("lx71_mounted", game.Battle!));
            rows.Add(("met riding: before, the way in, the menu, from the side", row));
            LandLeave();
        }
        if (rows.Count > 0) InPlaceSheet("lx70_met", rows, 480, 270);
    }

    // ------------------------------------------------------------------ two giants on a side

    void EveryGiants()
    {
        if (!Wanted("lx80_giants")) return;
        LastBag("Dynamax Band");
        var partner = EveryOf("paldea_mochi_kieran_1");
        partner.DynamaxBand = true;
        EveryTeam(partner, LandMon("Poliwrath", 60, "Liquidation"));
        var b = EveryTrainer(new[] { "student_lucia", "student_iris" }, new[] { LandMon("Lycanroc", 100, "Crunch"), LandMon("Pikachu", 40, "Thunderbolt") },
            t => { EveryTeam(t[0], LandMon("Mudsdale", 90, "Heavy Slam")); t[0].DynamaxBand = true; EveryTeam(t[1], LandMon("Houndoom", 90, "Flamethrower")); t[1].DynamaxBand = true; }, partner, out _);
        var rows = new List<(string, List<Image>)>();
        rows.Add(("the menu, from the side", EveryMenu("lx80_giants_before", b)));
        BackToTheMenu(b);
        EveryWhole(b);
        b.SelectMainMenuOption(0);
        Skip(0.1);
        b.ToggleLaterMechanic();
        b.SelectMove(0);
        Skip(0.1);
        if (b.HUD.MenuState == BattleMenuState.SelectTarget) b.SelectTarget(0);
        var grows = new List<Image>();
        var told = new HashSet<EffectCue>();
        for (int i = 0; i < 6000 && b.HUD.MenuState != BattleMenuState.Main && !b.IsBattleOver; i++)
        {
            if (b.Anim.Cues.FirstOrDefault(c => (c.Kind == CueKind.Dynamax && c.Age - c.Lead > 1.3f || c.Kind == CueKind.Move && c.MaxMove && c.Age > 0.4f) && !told.Contains(c)) is { } seen)
            {
                told.Add(seen);
                grows.Add(LandImage());
                EveryChecks($"lx80 {seen.Kind} {seen.Move}", b, false);
            }
            if (i % 60 == 59) Confirm(b);
            Skip(1 / 60.0);
            if (i % 200 == 0) EveryWhole(b);
        }
        rows.Add(("the turn they grow in: each growth, each Max Move as it lands", grows));
        rows.Add(("the menu with the giants, from the side", EveryMenu("lx80_giants", b)));
        for (int slot = 0; slot < 2; slot++) Console.WriteLine($"  slot {slot}: {game.BattleRenderer.LandGiantOf(BattleSide.Player, slot)} and {game.BattleRenderer.LandGiantOf(BattleSide.Enemy, slot)} m tall and back");
        InPlaceSheet("lx80_giants", rows, 560, 315);
        LandLeave();
        LastBag();
    }
}
