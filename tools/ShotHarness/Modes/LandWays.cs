using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 50 · IP3: the camera of a battle on the land, and the ways in and out

    void LandWaysParts(Func<string, bool> part)
    {
        LandSite site = null;
        LandSite Site() => site ??= FindLand("meadow", 9f, 12f, (0f, 0.05f), wet: false);
        if (part("ways")) LandTheWays(Site());
        if (part("turn")) LandATurn(Site());
        if (part("hand")) LandByHand(Site());
        if (part("photo")) LandAPhoto(Site());
        if (part("ends")) LandTheEnds(Site());
        if (part("band")) LandABand();
    }

    /// <summary>The transition under way drawn frame by frame, a picture at each share of it, until the state is another.</summary>
    void LandStrip(string name, GameState until, params float[] shares)
    {
        var cells = new List<(Image, string)>();
        int next = 0, on = 0, curtain = 0;
        Vector3? was = null;
        float most = 0f;
        for (int i = 0; i < 900 && game.State != until; i++)
        {
            Frames(1);
            if (game.State == GameState.Transition)
            {
                var (land, share) = game.LandWay;
                if (land) on++; else curtain++;
                var eye = game.OpenRenderer!.Camera.Position;
                if (was is { } before) most = MathF.Max(most, Vector3.Distance(before, eye));
                was = eye;
                if (land && next < shares.Length && share >= shares[next]) cells.Add((LandImage(), $"{name}  {shares[next++]:0.00} of the way"));
            }
        }
        Console.WriteLine($"  {name}: {on} frames on the land and {curtain} under a curtain; the camera moved {most:0.00} m in a frame at the most");
        if (on == 0) Console.WriteLine($"!! {name}: the way was never the land's");
        if (cells.Count > 0) LandSheet(name, cells);
    }

    /// <summary>A wild Pokémon met at a site with the ground's own answer, up to the first frame of the way in.</summary>
    void LandBegin(LandSite site, string mine, string foe, string[] moves, string[] foes = null, int level = 40, int foeLevel = 40, float ahead = 1f)
    {
        LandTeam(LandMon(mine, level, moves), LandMon("Fuecoco", 30));
        LandStand(site);
        Frames(8);
        var feet = game.OpenField!.Player.Pos;
        var way = Vector2.Normalize(site.Foe - site.Own);
        game.MeetWildAt(LandMon(foe, foeLevel, foes ?? new[] { "Splash" }), OpenPos.FromMetres(feet.MetresX + way.X * ahead, feet.MetresY, feet.MetresZ + way.Y * ahead));
    }

    static readonly float[] LandWhole = { 0.02f, 0.18f, 0.34f, 0.5f, 0.62f, 0.7f, 0.85f, 0.98f };

    void LandTheWays(LandSite site)
    {
        LandBegin(site, "Sprigatito", "Lechonk", new[] { "Tackle" }, foeLevel: 20);
        LandStrip("ld60_the_way_in", GameState.Battle, LandWhole);
        var b = game.Battle!;
        Skip(0.4);
        ShootLand("ld61_met", b);
        ToMainMenu(b);
        b.EnemyPokemon.CurrentHP = 1;
        b.SelectMainMenuOption(0);
        Skip(0.1);
        b.SelectMove(0);
        for (int i = 0; i < 200 && game.State == GameState.Battle; i++) { Skip(0.5); if (game.State == GameState.Battle) Confirm(b); }
        LandStrip("ld62_the_way_out", GameState.Overworld, LandWhole);
        Frames(1);
        Shot("ld62b_the_field_again");
        // From the shoulder of a street, where the line is slid or turned: whoever stands there walks over
        var gate = landMap.Markers.Where(m => (landMap.AreaAt(m.Pos)?.Key ?? "").Contains("mesagoza")).ToList();
        foreach (var marker in gate)
        {
            var search = BattleGround.Find(landMap, new BattleAsk(marker.Pos, marker.Pos.Plus(0, 0, 1000), 0.6, 0.6));
            if (search.Place is not { Slid: > 4 } place) continue;
            LandLeave();
            LandTeam(LandMon("Sprigatito", 40, "Tackle"), LandMon("Fuecoco", 30));
            PutInLab(landMap, marker.Pos, 0, 0);
            Frames(8);
            game.MeetWildAt(LandMon("Lechonk", 20, "Splash"), game.OpenField!.Player.Pos.Plus(0, 0, 1000));
            Console.WriteLine($"  ld63 at {marker.Name}: {place}");
            LandStrip("ld63_the_way_in_slid", GameState.Battle, LandWhole);
            break;
        }
        LandLeave();
        // A trainer's, from their own line on the map
        LandBeforeTrainer("student_lucia");
        LandStrip("ld64_a_trainers_way_in", GameState.Battle, LandWhole);
        Skip(0.6);
        ShootLand("ld65_their_line", game.Battle!);
        b = game.Battle!;
        for (int i = 0; i < 400 && game.State == GameState.Battle; i++)
        {
            Skip(0.4);
            if (game.State != GameState.Battle) break;
            if (b.HUD.MenuState == BattleMenuState.Main) { b.EnemyPokemon.CurrentHP = 1; b.PlayerPokemon.CurrentHP = b.PlayerPokemon.MaxHP; b.SelectMainMenuOption(0); Skip(0.1); b.SelectMove(1); }
            else Confirm(b);
        }
        LandStrip("ld65b_a_trainers_way_out", GameState.Overworld, LandWhole);
        LandLeave();
    }

    OpenPerson LandBeforeTrainer(string key, string leader = null)
    {
        var person = landMap.People.First(p => p.Key == key);
        LandTeam(LandMon("Lycanroc", 60, "Tackle", "Stone Edge"), LandMon("Fuecoco", 30));
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        double yaw = OpenYaw.Radians(person.Yaw), x = person.Pos.MetresX + Math.Sin(yaw) * 2, z = person.Pos.MetresZ + Math.Cos(yaw) * 2;
        double y = landMap.Ground.Footing(x, z, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY;
        PutInLab(landMap, OpenPos.FromMetres(x, y, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
        Frames(8);
        var npc = engine.NpcOf(landMap, person);
        if (leader != null) { npc.NpcType = "ROARK"; npc.TrainerData = new Trainer(); TrainerDatabase.Fill(npc.TrainerData, TrainerDatabase.Get(leader)!); }
        game.StartTrainerBattle(npc);
        return person;
    }

    /// <summary>A turn as its director films it: each kind of shot as it comes, with what was asked of the land.</summary>
    void LandATurn(LandSite site)
    {
        foreach (var (name, mine, foe, move, back) in new[] { ("ld66_small", "Sprigatito", "Lechonk", "Magical Leaf", "Tackle"), ("ld67_middling", "Garchomp", "Mudbray", "Hyper Beam", "Stomp"), ("ld68_large", "Pikachu", "Wailord", "Thunderbolt", "Water Gun"), ("ld69_a_large_one_of_ones_own", "Wailord", "Pikachu", "Water Gun", "Thunder Shock"), ("ld69b_on_a_hillside", "Lycanroc", "Mudbray", "Stone Edge", "Stomp") })
        {
            if (!Wanted(name)) continue;
            var at = name.EndsWith("hillside") ? FindLand("hillside", 9.5f, 12f, (0.16f, 0.34f), wet: false) : site;
            var b = LandMeet(at, mine, foe, new[] { move }, new[] { back }, 60, 60);
            ToMainMenu(b);
            ShootLand(name + "_menu", b);
            var cells = new List<(Image, string)>();
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.SelectMove(0);
            var told = new HashSet<(ShotKind, LandSubject, EffectCue)>();
            int waited = 0;
            for (int i = 0; i < 1800 && (b.HUD.MenuState != BattleMenuState.Main || i < 30) && !b.IsBattleOver; i++)
            {
                b.PlayerPokemon.CurrentHP = Math.Max(1, b.PlayerPokemon.CurrentHP);
                if (i % 75 == 74) Confirm(b);
                Frames(1);
                if (game.BattleLand is not { } land) { Console.WriteLine($"!! {name}: on its stage"); break; }
                var film = land.Director;
                var cue = b.Anim.Cues.LastOrDefault(c => c.Kind == CueKind.Move);
                // (a shot is looked at a few frames after it is taken: one eased to has arrived by then)
                if (film.Subject == LandSubject.Menu || !told.Add((film.Kind, film.Subject, cue)) && waited == 0) continue;
                if (waited == 0) { waited = 1; Frames(5); cells.Add((LandImage(), $"{film.Kind} of {film.Subject}, {cue?.Move}")); waited = 0; }
            }
            if (cells.Count > 0) LandSheet(name, cells.Take(12).ToList(), 3);
            TellLand(name, b);
            LandLeave();
        }
    }

    void LandByHand(LandSite site)
    {
        var b = LandMeet(site, "Garchomp", "Mudbray", new[] { "Slash" });
        ToMainMenu(b);
        var cells = new List<(Image, string)>();
        for (int k = 0; k < 6; k++)
        {
            cells.Add((LandImage(), $"turned {k * 60} degrees"));
            for (int i = 0; i < 60; i++) { game.TurnTheLandCamera(Math.PI / 180, 0); Frames(1); }
        }
        for (int i = 0; i < 40; i++) { game.TurnTheLandCamera(Math.PI / 240, 0.02); Frames(1); }
        cells.Add((LandImage(), "round and up"));
        b.SelectMainMenuOption(0);
        Skip(0.1);
        b.SelectMove(0);
        Skip(1.6);
        cells.Add((LandImage(), "chosen, and the hand let go"));
        LandSheet("ld70_turned_by_hand", cells);
        LandLeave();
    }

    void LandAPhoto(LandSite site)
    {
        var b = LandMeet(site, "Garchomp", "Mudbray", new[] { "Slash" });
        ToMainMenu(b);
        Shot("ld71_before_a_photo");
        if (!game.OpenBattlePhoto()) { Console.WriteLine("!! no photo on the land"); return; }
        var photo = game.BattlePhoto!;
        photo.InterfaceHidden = true;
        Frames(3);
        Shot("ld71b_a_photo_begun");
        photo.Turn(new Vector2(1f, -0.4f), 0.9f);
        photo.ZoomBy(2);
        Frames(3);
        Shot("ld72_a_photo_turned");
        photo.Turn(new Vector2(-0.6f, 1f), 3f);
        photo.InterfaceHidden = false;
        while (photo.Time != TimeOfDay.Twilight) { while (photo.Row != BattlePhotoRow.Time) photo.MoveRow(1); photo.Change(1); }
        while (photo.Row != BattlePhotoRow.Filter) photo.MoveRow(1);
        photo.Change(1);
        photo.PanelOpen = true;
        Frames(3);
        Shot("ld73_a_photo_low_at_dusk");
        game.CloseBattlePhoto();
        Frames(20);
        Shot("ld73b_the_battle_again");
        LandLeave();
    }

    void LandTheEnds(LandSite site)
    {
        // A ball, from the hand to the hand
        var b = LandMeet(site, "Sprigatito", "Lechonk", new[] { "Tackle" });
        ToMainMenu(b);
        b.UseBagItem("Master Ball");
        var cells = new List<(Image, string)>();
        foreach (float at in new[] { 0.5f, 0.8f, 1.1f, 1.32f, 1.6f, 2.2f, 3f, 4.4f })
        {
            for (int i = 0; i < 900 && (b.Anim.Ball?.Age ?? 0f) < at; i++) { if (b.Anim.Ball == null && i % 60 == 59) Confirm(b); Frames(1); }
            cells.Add((LandImage(), $"the ball at {b.Anim.Ball?.Age:0.00} s, {game.BattleLand?.Director.Kind}"));
        }
        LandSheet("ld74_a_ball", cells);
        for (int i = 0; i < 60 && game.State == GameState.Battle; i++) { Skip(0.6); if (game.State == GameState.Battle) Confirm(b); }
        LandStrip("ld74b_caught_the_way_out", GameState.Overworld, LandWhole);
        LandLeave();

        // Running
        b = LandMeet(site, "Garchomp", "Lechonk", new[] { "Tackle" });
        ToMainMenu(b);
        cells.Clear();
        b.SelectMainMenuOption(3);
        for (int i = 0; i < 300 && b.Anim.ClosingAge < 0f; i++) { if (i % 60 == 59) Confirm(b); Frames(1); }
        foreach (float at in new[] { 0.15f, 0.45f, 0.75f, 1.1f, 1.7f, 2.3f })
        {
            for (int i = 0; i < 200 && b.Anim.ClosingAge < at; i++) Frames(1);
            cells.Add((LandImage(), $"got away {b.Anim.ClosingAge:0.00} s ago"));
        }
        LandSheet("ld75_running", cells);
        for (int i = 0; i < 20 && game.State == GameState.Battle; i++) { Skip(0.3); if (game.State == GameState.Battle) Confirm(b); }
        LandStrip("ld75b_running_the_way_out", GameState.Overworld, LandWhole);
        LandLeave();

        // A win, as its lines are read; and a loss, which closes to the dark
        b = LandMeet(site, "Garchomp", "Lechonk", new[] { "Tackle" }, level: 40, foeLevel: 30);
        ToMainMenu(b);
        b.EnemyPokemon.CurrentHP = 1;
        UntilTheCue(b, 0, 0.5f);
        for (int i = 0; i < 900 && b.Anim.ClosingAge < 0.9f && game.State == GameState.Battle; i++) { if (i % 60 == 59 && b.Anim.ClosingAge < 0f) Confirm(b); Frames(1); }
        ShootLand("ld76_won", b);
        LandLeave();
        LandTeam(LandMon("Sprigatito", 5, "Splash"));
        LandStand(site);
        var feet = game.OpenField!.Player.Pos;
        game.MeetWildAt(LandMon("Garchomp", 60, "Slash"), feet.Plus(0, 0, 1000));
        for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
        b = game.Battle!;
        ToMainMenu(b);
        b.SelectMainMenuOption(0);
        Skip(0.1);
        b.SelectMove(0);
        for (int i = 0; i < 1500 && b.Anim.ClosingAge < 0.9f && game.State == GameState.Battle; i++) { if (i % 60 == 59 && b.Anim.ClosingAge < 0f) Confirm(b); Frames(1); }
        ShootLand("ld77_lost", b);
        LandLeave();
    }

    /// <summary>A Gym Leader's band over the land: someone of the map given a Leader's name and team for the shot, met as anyone is.</summary>
    void LandABand()
    {
        LandBeforeTrainer("student_lucia", "leader_roark");
        var cells = new List<(Image, string)>();
        foreach (float at in new[] { 0.3f, 0.9f, 1.8f, 2.6f, 3.2f })
        {
            for (int i = 0; i < 400 && game.TransitionClosing && game.TransitionSeconds < at; i++) Frames(1);
            cells.Add((LandImage(), $"{game.TransitionKind} at {at:0.0} s"));
        }
        for (int i = 0; i < 400 && game.TransitionClosing; i++) Frames(1);
        Frames(14);
        cells.Add((LandImage(), "opening on the land"));
        for (int i = 0; i < 400 && game.State != GameState.Battle; i++) Frames(1);
        Skip(0.7);
        cells.Add((LandImage(), $"their line, {game.BattleLand?.Director.Kind}"));
        BackToTheMenu(game.Battle!);
        cells.Add((LandImage(), "the menu"));
        LandSheet("ld78_a_band", cells);
        TellLand("ld78", game.Battle!);
        LandLeave();
    }
}
