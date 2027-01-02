using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 50 · IP11: what lasts and what is giant, on the land

    /// <summary>
    /// Plan 50 · IP11 (not part of <c>all</c>; nothing in the game draws a battle on the land yet): everything that lasts in a
    /// battle and everything that changes who stands there, looked at on Paldea's land from the menu and from the side.
    /// <c>lg10_sides_*</c> what lies on a side, <c>lg20_field_*</c> the rooms and the terrains, <c>lg30_waits</c> what waits for a
    /// place and lands turns later, <c>lg40_weather_*</c> every weather coming, settled and going, <c>lg50_*</c> the land's own
    /// weather put away, <c>lg60_marks_*</c> the conditions that last and <c>lg61_held_*</c> what holds a foe at each turn's end,
    /// <c>lg70_*</c> a Mega Evolution, a Terastallization and what stays of them, <c>lg80_*</c> the player's own Dynamax from its call
    /// to its end, <c>lg85_*</c> a trainer's, <c>lg88_*</c> a Mega Dynamax and a giant on each side, <c>lg90_rules</c> what lasts as the battle's own rules bring it: Spikes, a
    /// Fire Spin's hold at a turn's end, a Doom Desire's star two turns on, a rain, and another Pokémon sent in among it all. <c>LAST_PART=sides|field|waits|weather|own|marks|held|change|giant|foe|both|rules</c>
    /// runs some; <c>LAST_GROUND=hillside|snow|water</c> is another ground than the meadow for the first of them. Prints where the camera
    /// stands, how tall the two are and what the finder gave; a line that begins with <c>!!</c> is a check that failed.
    /// </summary>
    public void LandLastMode()
    {
        engine.NewGameRegion = "Paldea";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        Frames(5);
        landMap = engine.OpenMapNamed("Paldea");
        if (landMap == null) { Console.WriteLine("!! no open map called Paldea"); return; }
        game.BattlesOnTheLand = true;
        string parts = Environment.GetEnvironmentVariable("LAST_PART") ?? "", ground = Environment.GetEnvironmentVariable("LAST_GROUND") ?? "meadow";
        bool Part(string name) => parts == "" || parts.Split(',').Contains(name);
        lastGround = ground;
        lastSite = ground switch
        {
            "hillside" => FindLand("hillside", 9.5f, 12f, (0.16f, 0.34f), wet: false),
            "snow" => FindLand("snow", 9f, 12f, (0f, 0.16f), wet: false, cover: OpenCover.Snow),
            "water" => FindLand("shore", 9f, 12f, (0f, 0.09f), wet: true),
            _ => FindLand("meadow", 9f, 12f, (0f, 0.05f), wet: false)
        };
        if (Part("sides")) LastSides();
        if (Part("field")) LastField();
        if (Part("waits")) LastWaits();
        if (Part("weather")) LastWeather();
        if (Part("own")) LastOwnWeather();
        if (Part("marks")) LastMarks();
        if (Part("held")) LastHeld();
        if (Part("change")) LastChanges();
        if (Part("giant")) LastGiant();
        if (Part("foe")) LastFoesGiant();
        if (Part("both")) LastBoth();
        if (Part("rules")) LastByTheRules();
        Console.WriteLine(lastWrong == 0 ? "  every check held" : $"!! {lastWrong} checks failed");
    }

    LandSite lastSite;
    string lastGround = "meadow";
    int lastWrong;

    void LastWrong(string what)
    {
        lastWrong++;
        Console.WriteLine("!! " + what);
    }

    /// <summary>A battle at its menu on the ground asked for.</summary>
    BattleEngine LastMeet(string mine = "Lycanroc", string foe = "Mudbray", string[] moves = null, string[] foes = null, int level = 40, int foeLevel = 40)
    {
        BattleEngine b;
        if (lastGround == "water")
        {
            b = InPlaceMeet("water", lastSite, mine, foe);
            if (moves != null) { b.PlayerPokemon.Moves.Clear(); foreach (var m in moves) b.PlayerPokemon.Moves.Add(new Move(MoveDatabase.Get(m)!)); }
        }
        else b = LandMeet(lastSite, mine, foe, moves ?? new[] { "Splash" }, foes, level, foeLevel);
        ToMainMenu(b);
        if (game.BattleLand == null) LastWrong($"{mine} and {foe} have their stage ({game.BattleLandSearch?.Fault})");
        LastTold(b);
        return b;
    }

    void LastTold(BattleEngine b)
    {
        if (game.BattleLand is not { } on) return;
        Console.WriteLine($"  {b.PlayerPokemon.Species.Name} and {b.EnemyPokemon.Species.Name}: {on.Place.Length:0.0} m, half width {on.Place.HalfWidth:0.0}, {on.Actor.SizeOf(BattleSide.Player).Tall:0.0} and {on.Actor.SizeOf(BattleSide.Enemy).Tall:0.0} m tall, slid {on.Place.Slid:0.0}");
    }

    Image LastFrom(BattleLandShot shot, int frames = 2)
    {
        game.BattleRenderer.LandShot = shot;
        Frames(frames);
        var img = LandImage();
        game.BattleRenderer.LandShot = BattleLandShot.Directed;
        return img;
    }

    void LastBoards(string name, List<(string Label, List<Image> Row)> rows, int each = 4)
    {
        for (int at = 0; at < rows.Count; at += each) InPlaceSheet($"{name}_{at / each:00}", rows.Skip(at).Take(each).ToList(), 800, 450);
    }

    // ------------------------------------------------------------------ what lies there

    // (one battle for all of them: the land is far to load)
    void LastSides()
    {
        var rows = new List<(string, List<Image>)>();
        var b = LastMeet();
        foreach (var what in Enum.GetValues<SideCondition>())
            LastLies(b, rows, "lg10_sides_" + what, up =>
            {
                int layers = what == SideCondition.Spikes ? 3 : what == SideCondition.ToxicSpikes ? 2 : 1;
                foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) b.Anim.FieldLook.Set(side, what, up ? layers : 0);
            });
        LandLeave();
        LastBoards("lg10_sides", rows);
    }

    void LastLies(BattleEngine b, List<(string, List<Image>)> rows, string name, Action<bool> set)
    {
        if (!Wanted(name)) return;
        set(true);
        Skip(0.35);
        var comes = LastFrom(BattleLandShot.Menu);
        Skip(1.6);
        rows.Add(($"{name[(name.LastIndexOf('_') + 1)..]}: coming, at the menu, from the side", new List<Image> { comes, LastFrom(BattleLandShot.Menu), LastFrom(BattleLandShot.Side) }));
        var (standing, lying) = game.BattleRenderer.LandQuads;
        Console.WriteLine($"  {name}: {standing} over the land, {lying} on it, {game.BattleRenderer.LandRelics.Count} solid");
        set(false);
        Skip(1.2);
        if (b.Anim.FieldLook.Any) LastWrong($"{name} never went");
    }

    void LastField()
    {
        var rows = new List<(string, List<Image>)>();
        var b = LastMeet();
        foreach (var what in Enum.GetValues<FieldCondition>()) LastLies(b, rows, "lg20_field_" + what, up => b.Anim.FieldLook.Set(what, up));
        LandLeave();
        LastBoards("lg20_field", rows);
    }

    void LastWaits()
    {
        var rows = new List<(string, List<Image>)>();
        foreach (var (what, move) in new[] { (PlaceCondition.Wish, ""), (PlaceCondition.FutureSight, "Future Sight"), (PlaceCondition.DoomDesire, "Doom Desire") })
        {
            var b = LastMeet();
            var place = new Place(move == "" ? BattleSide.Player : BattleSide.Enemy, 0);
            b.Anim.FieldLook.Set(place, what, true);
            Skip(1.6);
            var row = new List<Image> { LastFrom(BattleLandShot.Menu), LastFrom(BattleLandShot.Side) };
            if (move != "")
            {
                b.Anim.FieldLook.Set(place, what, false);
                b.HUD.MenuState = BattleMenuState.Message;
                var data = MoveDatabase.Get(move)!;
                b.Anim.Cue(new EffectCue { Kind = CueKind.Move, Move = move, Type = data.Type, Category = data.Category, FromSide = BattleSide.Player, ToSide = BattleSide.Enemy, Arriving = true });
                float was = 0f;
                foreach (float at in new[] { 0.2f, 0.4f, 0.75f })
                {
                    if (was < 0.35f && at >= 0.35f) { Skip(0.35 - was); b.Anim.Hit(BattleSide.Enemy, 0, 1f); was = 0.35f; }
                    Skip(at - was);
                    was = at;
                    row.Add(LandImage());
                }
                b.HUD.MenuState = BattleMenuState.Main;
            }
            rows.Add(($"{what}: waiting, from the side{(move == "" ? "" : ", landing at 0.2, 0.4 and 0.75 s")}", row));
            LandLeave();
        }
        InPlaceSheet("lg30_waits", rows, 640, 360);
    }

    // ------------------------------------------------------------------ the weathers

    void LastWeather()
    {
        var rows = new List<(string, List<Image>)>();
        var b = LastMeet();
        foreach (var what in Enum.GetValues<BattleWeather>())
        {
            if (what == BattleWeather.None || !Wanted("lg40_weather_" + what)) continue;
            b.Anim.WeatherBegins(what);
            Skip(0.3);
            var row = new List<Image> { LastFrom(BattleLandShot.Menu, 1) };
            Skip(0.5);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            Skip(2.0);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            row.Add(LastFrom(BattleLandShot.Side, 2));
            b.Anim.WeatherClears();
            Skip(0.5);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            rows.Add(($"{what}: 0.3 s, 0.8 s, settled, from the side, half gone", row));
            var (standing, lying) = game.BattleRenderer.LandQuads;
            Console.WriteLine($"  {what}: {standing} quads over the land, {lying} on it, {game.OpenRenderer!.WeatherPieces} pieces in the air");
            Skip(1.5);
        }
        LandLeave();
        for (int at = 0; at < rows.Count; at += 3) InPlaceSheet($"lg40_weather_{at / 3:00}", rows.Skip(at).Take(3).ToList(), 640, 360);
    }

    /// <summary>The land's own weather: falling as the two meet, put away by another, and come back once that one is over.</summary>
    void LastOwnWeather()
    {
        if (!Wanted("lg50_own_weather")) return;
        var rows = new List<(string, List<Image>)>();
        foreach (var (own, called) in new[] { (FieldWeather.Rain, BattleWeather.Sun), (FieldWeather.Snow, BattleWeather.Sandstorm) })
        {
            game.OpenWeather = own;
            var b = LastMeet();
            Skip(1);
            var row = new List<Image> { LastFrom(BattleLandShot.Menu, 1) };
            b.Anim.WeatherBegins(called);
            Skip(0.45);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            Skip(2);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            b.Anim.WeatherClears();
            Skip(0.5);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            Skip(1.5);
            row.Add(LastFrom(BattleLandShot.Menu, 1));
            rows.Add(($"{own} of the land's own, {called} called: before, 0.45 s, settled, half gone, after", row));
            LandLeave();
        }
        game.OpenWeather = null;
        InPlaceSheet("lg50_own_weather", rows, 640, 360);
    }

    // ------------------------------------------------------------------ on a body

    void LastMarks()
    {
        var rows = new List<(string, List<Image>)>();
        foreach (var what in new[] { StatusCondition.Sleep, StatusCondition.Poison, StatusCondition.Burn, StatusCondition.Paralyze, StatusCondition.Freeze })
        {
            if (!Wanted("lg60_marks_" + what)) continue;
            var b = LastMeet();
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) b.Anim.Conditions.Tell(new StatusChanged(new Place(side, 0), what));
            Skip(2);
            var row = new List<Image> { LastFrom(BattleLandShot.Menu), LastFrom(BattleLandShot.Side) };
            LandLeave();
            rows.Add(($"{what}", row));
        }
        if (Wanted("lg60_marks_passing"))
        {
            var b = LastMeet();
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) b.Anim.Conditions.Tell(new VolatileChanged(new Place(side, 0), true, true));
            Skip(2);
            rows.Add(("confused and in love", new List<Image> { LastFrom(BattleLandShot.Menu), LastFrom(BattleLandShot.Side) }));
            LandLeave();
        }
        LastBoards("lg60_marks", rows, 3);
    }

    void LastHeld()
    {
        var rows = new List<(string, List<Image>)>();
        foreach (var what in new[] { BattleMoment.Bind, BattleMoment.Wrap, BattleMoment.FireSpin, BattleMoment.MagmaStorm, BattleMoment.Clamp, BattleMoment.Whirlpool, BattleMoment.SandTomb, BattleMoment.LeechSeed, BattleMoment.Ingrain, BattleMoment.Curse })
        {
            if (!Wanted("lg61_held_" + what)) continue;
            var b = LastMeet();
            b.HUD.MenuState = BattleMenuState.Message;
            var row = new List<Image>();
            b.Anim.Moment(BattleSide.Enemy, 0, what, what == BattleMoment.LeechSeed ? (BattleSide.Player, 0) : null);
            float was = 0f;
            foreach (float at in new[] { 0.2f, 0.45f, 0.75f })
            {
                Skip(at - was);
                was = at;
                row.Add(LandImage());
            }
            Skip(1);
            b.Anim.Moment(BattleSide.Player, 0, what, what == BattleMoment.LeechSeed ? (BattleSide.Enemy, 0) : null);
            Skip(0.45);
            row.Add(LandImage());
            b.HUD.MenuState = BattleMenuState.Main;
            rows.Add(($"{what}: on the foe at 0.2, 0.45 and 0.75 s, on one's own at 0.45", row));
            LandLeave();
        }
        for (int at = 0; at < rows.Count; at += 5) InPlaceSheet($"lg61_held_{at / 5:00}", rows.Skip(at).Take(5).ToList(), 640, 360);
    }

    // ------------------------------------------------------------------ who changes

    void LastBag(params string[] items)
    {
        foreach (var name in new[] { "Key Stone", "Dynamax Band", "Mega Max Band", "Tera Orb", "Z-Ring" })
            if (ItemDatabase.Get(name) is { } item)
            {
                while (game.Bag.GetQuantity(item) > 0) game.Bag.RemoveItem(item, game.Bag.GetQuantity(item));
                if (items.Contains(name)) game.Bag.AddItem(item);
            }
    }

    /// <summary>The player's first move chosen with a later mechanic, the battle run to its cue, and pictures of it at the ages asked.</summary>
    List<Image> LastChange(BattleEngine b, string name, CueKind kind, Action arm, float[] ages, int move = 0, BattleSide of = BattleSide.Player)
    {
        var row = new List<Image>();
        BackToTheMenu(b);
        b.SelectMainMenuOption(0);
        Skip(0.1);
        arm?.Invoke();
        b.SelectMove(move);
        EffectCue cue = null;
        for (int i = 0; i < 1500 && cue == null; i++)
        {
            cue = b.Anim.Cues.FirstOrDefault(c => c.Kind == kind && c.ToSide == of);
            if (cue != null) break;
            if (i % 60 == 59) Confirm(b);
            Skip(1 / 60.0);
        }
        if (cue == null) { LastWrong($"{name} never came"); return row; }
        foreach (float at in ages)
        {
            for (int i = 0; i < 400 && cue.Age < at && b.Anim.Cues.Contains(cue); i++) Skip(1 / 60.0);
            row.Add(LandImage());
            LastTellShot($"{name} {at:0.00}", b);
        }
        return row;
    }

    void LastTellShot(string name, BattleEngine b)
    {
        if (game.BattleLand is not { } on) return;
        var cam = game.OpenRenderer!.Camera;
        Console.WriteLine($"  {name}: filmed {on.Director.Kind} of {on.Director.Subject} from ({cam.Position.X:0.0}, {cam.Position.Y:0.0}, {cam.Position.Z:0.0}), {game.BattleRenderer.LandGiantOf(BattleSide.Player)} and {game.BattleRenderer.LandGiantOf(BattleSide.Enemy)} m tall and back, {game.BattleRenderer.LandQuads} quads, {game.BattleRenderer.LandThings.Count} solids");
        if (landMap.Ground.Footing(cam.Position.X, cam.Position.Z, cam.Position.Y + 30, cam.Position.Y - 0.2) is { } over && over.Y > cam.Position.Y) LastWrong($"{name}: the camera is under the ground");
    }

    void LastChanges()
    {
        var rows = new List<(string, List<Image>)>();
        var ages = new[] { 0.3f, 0.75f, 1.0f, 1.4f };
        List<Image> Stays(BattleEngine b)
        {
            BackToTheMenu(b);
            Skip(1);
            return new List<Image> { LastFrom(BattleLandShot.Menu), LastFrom(BattleLandShot.Side) };
        }
        if (Wanted("lg70_mega"))
        {
            LastBag("Key Stone");
            LandTeamHolds = "Lucarionite";
            var b = LastMeet("Lucario", "Mudbray", new[] { "Swords Dance" });
            var row = LastChange(b, "a Mega Evolution", CueKind.Mega, () => b.ToggleLaterMechanic(), ages);
            row.AddRange(Stays(b));
            rows.Add(("a Mega Evolution at 0.3, 0.75, 1.0 and 1.4 s, then at the menu and from the side", row));
            LandLeave();
        }
        foreach (var type in new[] { PokemonType.Fairy, PokemonType.Ice })
        {
            if (!Wanted("lg71_tera")) continue;
            LastBag("Tera Orb");
            LandTeamHolds = null;
            var b = LastMeet("Lucario", "Mudbray", new[] { "Swords Dance" });
            b.PlayerPokemon.TeraType = new TeraType(type, false);
            var row = LastChange(b, $"a {type} Terastallization", CueKind.Tera, () => b.ToggleTera(), ages);
            row.AddRange(Stays(b));
            rows.Add(($"a Terastallization ({type}) at the same moments, then at the menu and from the side", row));
            LandLeave();
        }
        LandTeamHolds = null;
        LastBag();
        InPlaceSheet("lg70_changes", rows, 640, 360);
    }

    /// <summary>What the first of the next battle's team holds, or null.</summary>
    string LandTeamHolds;

    // ------------------------------------------------------------------ giants

    static readonly float[] GrowthAges = { 0.2f, 0.6f, 0.9f, 1.25f, 1.6f, 1.9f, 2.3f };

    void LastGiant()
    {
        LastBag("Dynamax Band");
        foreach (var (name, mine, foe, gmax) in new[] { ("lg80_own_giant", "Lycanroc", "Mudbray", false), ("lg81_own_gmax", "Charizard", "Lechonk", true), ("lg82_a_small_ones", "Pikachu", "Wailord", false) })
        {
            if (!Wanted(name)) continue;
            LandTeamGmax = gmax;
            var b = LastMeet(mine, foe, new[] { gmax ? "Flamethrower" : "Tackle", "Protect" }, foeLevel: 100);
            LastSee(b);
            var rows = new List<(string, List<Image>)>();
            rows.Add(($"{mine} Dynamaxes: 0.2 to 2.3 s from its trainer's call", LastChange(b, name, CueKind.Dynamax, () => b.ToggleLaterMechanic(), GrowthAges)));
            // Its Max Move, then the menu, and its end at the third turn's
            rows.Add(("its Max Move at 0.1, 0.35, 0.6, 1.0 s; then the menu, from the side, the menu turned half round", LastMaxMove(b, BattleSide.Player)));
            BackToTheMenu(b);
            LastSee(b);
            Skip(1);
            rows[^1].Item2.Add(LandImage());
            rows[^1].Item2.Add(LastFrom(BattleLandShot.Side));
            for (int i = 0; i < 30; i++) { game.TurnTheLandCamera(0.08, 0); Frames(1); }
            rows[^1].Item2.Add(LandImage());
            ShootLand(name + "_menu_turned", b);
            var end = new List<Image>();
            for (int turn = 0; turn < 4 && end.Count == 0 && !b.IsBattleOver; turn++)
            {
                LastSee(b);
                BackToTheMenu(b);
                b.SelectMainMenuOption(0);
                Skip(0.1);
                b.SelectMove(1);
                for (int i = 0; i < 1500 && b.HUD.MenuState != BattleMenuState.Main; i++)
                {
                    if (b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.DynamaxEnd) is { } cue)
                    {
                        foreach (float at in new[] { 0.15f, 0.45f, 0.7f, 0.95f })
                        {
                            while (cue.Age < at && b.Anim.Cues.Contains(cue)) Skip(1 / 60.0);
                            end.Add(LandImage());
                            LastTellShot($"{name}, its end {at:0.00}", b);
                        }
                        break;
                    }
                    if (i % 60 == 59) Confirm(b);
                    Skip(1 / 60.0);
                }
            }
            if (end.Count == 0) LastWrong($"{name}: its Dynamax never ended");
            rows.Add(("its end at 0.15, 0.45, 0.7 and 0.95 s", end));
            InPlaceSheet(name, rows, 560, 315);
            LandLeave();
        }
        LandTeamGmax = false;
        LastBag();
    }

    bool LandTeamGmax;

    /// <summary>Both made whole, so that a battle goes on.</summary>
    static void LastSee(BattleEngine b)
    {
        foreach (var p in new[] { b.PlayerPokemon, b.EnemyPokemon })
        {
            p.CurrentHP = p.MaxHP;
            foreach (var m in p.Moves) m.CurrentPP = m.MaxPP;
        }
    }

    List<Image> LastMaxMove(BattleEngine b, BattleSide from)
    {
        var row = new List<Image>();
        EffectCue cue = null;
        for (int i = 0; i < 1500 && cue == null && b.HUD.MenuState != BattleMenuState.Main; i++)
        {
            cue = b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Move && c.MaxMove && c.FromSide == from);
            if (cue != null) break;
            if (i % 60 == 59) Confirm(b);
            Skip(1 / 60.0);
        }
        if (cue == null) { LastWrong("no Max Move came"); return row; }
        foreach (float at in new[] { 0.1f, 0.35f, 0.6f, 1.0f })
        {
            while (cue.Age < at && b.Anim.Cues.Contains(cue)) Skip(1 / 60.0);
            row.Add(LandImage());
            LastTellShot($"{cue.Move} {at:0.00}", b);
        }
        return row;
    }

    /// <summary>A trainer of the map with a giant of their own.</summary>
    void LastFoesGiant()
    {
        if (!Wanted("lg85_foes_giant")) return;
        LastBag();
        var b = LastTrainer("Lycanroc", "Mudsdale");
        if (b == null) return;
        LastSee(b);
        var rows = new List<(string, List<Image>)>();
        rows.Add(("a trainer's Mudsdale Dynamaxes", LastChange(b, "lg85", CueKind.Dynamax, null, GrowthAges, of: BattleSide.Enemy)));
        rows.Add(("its Max Move, then the menu, from the side, and the attacker's own move on it", LastMaxMove(b, BattleSide.Enemy)));
        BackToTheMenu(b);
        LastSee(b);
        Skip(1);
        rows[^1].Item2.Add(LandImage());
        ShootLand("lg85_foes_giant_menu", b);
        rows[^1].Item2.Add(LastFrom(BattleLandShot.Side));
        if (UntilTheCue(b, 1, 0.37f)) { rows[^1].Item2.Add(LandImage()); LastTellShot("Tackle on it", b); }
        InPlaceSheet("lg85_foes_giant", rows, 560, 315);
        LandLeave();
    }

    BattleEngine LastTrainer(string mine, string foe, bool mega = false)
    {
        var person = landMap.People.First(p => p.Key == "student_lucia");
        LandTeam(LandMon(mine, 100, "Splash", "Tackle"), LandMon("Fuecoco", 30));
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        double yaw = OpenYaw.Radians(person.Yaw), x = person.Pos.MetresX + Math.Sin(yaw) * 2, z = person.Pos.MetresZ + Math.Cos(yaw) * 2;
        double y = landMap.Ground.Footing(x, z, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY;
        PutInLab(landMap, OpenPos.FromMetres(x, y, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
        var npc = engine.NpcOf(landMap, person);
        var was = npc.TrainerData!;
        var theirs = was.Copied();
        theirs.Party.Clear();
        theirs.DynamaxBand = true;
        theirs.Party.Add(LandMon(foe, 60, "Earthquake", "Body Slam", "Heavy Slam"));
        npc.TrainerData = theirs;
        game.StartTrainerBattle(npc);
        for (int i = 0; i < 1800 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
        npc.TrainerData = was;
        var b = game.Battle!;
        BackToTheMenu(b);
        if (game.BattleLand == null) { LastWrong($"the trainer's battle has its stage ({game.BattleLandSearch?.Fault})"); LandLeave(); return null; }
        LastTold(b);
        return b;
    }

    void LastBoth()
    {
        if (!Wanted("lg88_both")) return;
        LastBag("Key Stone", "Mega Max Band", "Dynamax Band");
        LandTeamHolds = "Lucarionite";
        var b = LastTrainer("Lucario", "Mudsdale");
        LandTeamHolds = null;
        if (b == null) return;
        LastSee(b);
        var rows = new List<(string, List<Image>)>();
        rows.Add(("a Mega Dynamax", LastChange(b, "lg88", CueKind.Dynamax, () => { b.ToggleLaterMechanic(); b.ToggleLaterMechanic(); }, GrowthAges)));
        for (int i = 0; i < 1500 && b.HUD.MenuState != BattleMenuState.Main; i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
        LastSee(b);
        Skip(1);
        rows.Add(("a giant on each side: the menu, from the side", new List<Image> { LandImage(), LastFrom(BattleLandShot.Side) }));
        ShootLand("lg88_both_menu", b);
        InPlaceSheet("lg88_both", rows, 560, 315);
        LandLeave();
        LastBag();
    }

    /// <summary>Nothing laid by hand: five turns of the battle's own.</summary>
    void LastByTheRules()
    {
        if (!Wanted("lg90_rules")) return;
        var b = LastMeet("Lycanroc", "Mudbray", new[] { "Spikes", "Fire Spin", "Doom Desire", "Rain Dance" }, level: 50, foeLevel: 100);
        (b.Random as BattleRandom)?.Force(RollKind.Accuracy, 0);
        var row = new List<Image>();
        bool Waits(string what, Func<bool> there)
        {
            for (int i = 0; i < 2400 && !there(); i++) { if (i % 60 == 59 && b.HUD.MenuState != BattleMenuState.Main) Confirm(b); Skip(1 / 60.0); }
            if (!there()) LastWrong(what + " never came");
            return there();
        }
        void Turn(int move)
        {
            BackToTheMenu(b);
            LastSee(b);
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.SelectMove(move);
            Skip(0.2);
        }
        Turn(0);
        if (Waits("the caltrops", () => b.Anim.FieldLook.Of(BattleSide.Enemy, SideCondition.Spikes).Up)) { Skip(0.25); row.Add(LandImage()); }
        Turn(1);
        if (Waits("the hold", () => b.Anim.Cues.Any(c => c.Kind == CueKind.Moment && c.Moment == BattleMoment.FireSpin && c.Age > 0.4f))) { row.Add(LandImage()); LastTellShot("held", b); }
        Turn(2);
        Turn(3);
        Waits("the rain", () => b.Anim.Weather == BattleWeather.Rain && b.Anim.WeatherAge > 0.6f);
        row.Add(LandImage());
        for (int turn = 0; turn < 3 && !b.Anim.Cues.Any(c => c.Arriving); turn++)
        {
            for (int i = 0; i < 1500 && b.HUD.MenuState != BattleMenuState.Main && !b.Anim.Cues.Any(c => c.Arriving); i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            if (b.HUD.MenuState == BattleMenuState.Main) Turn(0);
        }
        if (Waits("the star", () => b.Anim.Cues.Any(c => c.Arriving && c.Age > 0.4f))) { row.Add(LandImage()); LastTellShot("the star", b); }
        BackToTheMenu(b);
        b.SelectSwitch(1);
        BackToTheMenu(b);
        Skip(1);
        row.Add(LandImage());
        InPlaceSheet("lg90_rules", new() { ("by the rules: Spikes, Fire Spin's hold, Rain Dance, Doom Desire's star, another sent in", row) }, 640, 360);
        LandLeave();
    }
}
