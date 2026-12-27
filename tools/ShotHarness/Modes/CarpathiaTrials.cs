using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    /// <summary>
    /// Plan 46's trials in the open (not part of <c>all</c>; <c>TRIALS_PART=flock</c>, <c>sledge</c>, <c>buoys</c> or <c>bells</c> runs one): Vasile's round-up (CP21)
    /// on Route 4, driven by the drive's own autopilot through the game's own frames, from the marker its script puts the
    /// player on to the script the game starts at its end: the lambs in the meadow, the first cart, the bends, the square
    /// and the fold (tr00 to tr09). It prints where the flock has come every ten seconds and how the drive ended.
    /// Then Viorica's sledge run (CP22) the same way: the sledge at the rim, each gate as it is passed, the bone and her word
    /// (tr20 to tr33), each gate's time and speed printed; and CP19's two: Nicoleta's boat course (tr40 to tr53, each buoy's
    /// time) and Pavel's bell glide (tr60 to tr79, each hop's heights, with a fall made on purpose and taken back up from).
    /// </summary>
    public void CarpathiaTrialsMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 18));
        FieldRigs.Patient = true;
        Frames(10);
        var carpathia = engine.OpenMapNamed("Carpathia");
        if (carpathia == null) { Console.WriteLine("!! no open map called Carpathia"); return; }
        string part = Environment.GetEnvironmentVariable("TRIALS_PART") ?? "";
        if (part.Length == 0 || part == "flock") TheRoundUp(carpathia);
        if (part.Length == 0 || part == "sledge") TheSledgeRun(carpathia);
        if (part.Length == 0 || part == "buoys") TheBoatCourse(carpathia);
        if (part.Length == 0 || part == "bells") TheBellGlide(carpathia);
    }

    /// <summary>A frame of the open field steered by a trial's autopilot: the stick's tilt and the run button, as a player's.</summary>
    void SteeredFrames(OpenInput input, int frames)
    {
        var tilt = ActionFrame.Stick((sbyte)Math.Round(input.StickX * 127), (sbyte)Math.Round(input.StickZ * 127));
        if (input.Run) tilt = tilt with { Down = tilt.Down | ActionFrame.Press(GameAction.Run).Down };
        if (input.Jump)
        {
            var press = ActionFrame.Press(GameAction.Confirm);
            tilt = tilt with { Down = tilt.Down | press.Down, Pressed = tilt.Pressed | press.Pressed };
        }
        InputManager.Feed(tilt);
        Frames(frames);
        InputManager.Feed(null);
    }

    /// <summary>A trial's end script read to its end, and where it left the player.</summary>
    void ReadTheEnd(string trial, string variable, string shot)
    {
        Console.WriteLine($"  {trial}: the script now: {game.ScriptNow}");
        Frames(40);
        Shot(shot);
        for (int i = 0; i < 60 && engine.ScriptRunning; i++) { InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null); Frames(20); }
        Console.WriteLine($"  {trial}: afterwards on {game.Map.Name}, in an open map: {game.OpenField != null}, {variable} {game.Story.Var(variable)}, grants {game.OpenField?.Grants}");
    }

    /// <summary>The open camera's place by hand for a shot or two.</summary>
    void FromHere(double x, double y, double z, double tx, double ty, double tz, string shot)
    {
        game.OpenView = (new System.Numerics.Vector3((float)x, (float)y, (float)z), new System.Numerics.Vector3((float)tx, (float)ty, (float)tz));
        Frames(2);
        Shot(shot);
        game.OpenView = null;
    }

    void TheBoatCourse(OpenMap carpathia)
    {
        // The harbour as the bake has it: the water and its depth along the buoys' columns
        for (double z = 800; z <= 975; z += 12.5)
        {
            var row = new System.Text.StringBuilder($"  z {z,6:0.0}:");
            for (double x = 1488; x <= 1534; x += 4)
            {
                var water = carpathia.Ground.WaterAt(x, z);
                var bed = carpathia.Ground.Footing(x, z, 50, -50, boxes: false);
                row.Append(water is { } w ? $" {w - (bed?.Y ?? -99):0.0}" : "    -");
            }
            Console.WriteLine(row);
        }
        if (carpathia.Marker(BuoyCourse.Start) is not { } start) { Console.WriteLine($"!! no marker {BuoyCourse.Start}"); return; }
        PutInOpenMap(carpathia, start.Pos, start.Yaw);
        game.Story.Set(BuoyCourse.WatchesFlag);
        game.Story.SetVar(BuoyCourse.Var, BuoyCourse.Under);
        Frames(3);
        if (game.Buoys is not { } course) { Console.WriteLine("!! the boat course never began"); return; }
        System.Threading.Thread.Sleep(12000);
        Frames(2);
        Shot("tr40_the_skiff_off_the_jetty");
        FromHere(1510.5, 3.2, 890.5, 1504.5, 1.1, 885.8, "tr40b_the_skiff");
        FromHere(1501.5, 2.6, 902, 1508, 1.2, 906, "tr40c_a_buoy");
        int passed = 0;
        for (int f = 0; f < 60 * (BuoyCourse.Seconds + 1) && !course.Over; f++)
        {
            SteeredFrames(course.Autopilot(game.OpenField!.Player.Pos), 1);
            if (f == 180) Shot("tr41_under_way");
            if (course.Next == passed || course.Over) continue;
            passed = course.Next;
            var p = game.OpenField!.Player.Pos;
            Console.WriteLine($"  buoys: {passed} at {BuoyCourse.Seconds - course.TicksLeft / (double)OpenClock.TicksPerSecond:0.0} s, {course.Speed:0.0} m/s, heel {course.Heel:0.00}, at {p}");
            Shot($"tr{41 + passed}_buoy_{passed}");
        }
        Console.WriteLine($"  buoys: {(course.Won ? "in time" : "not in time")}, {course.Next} passed, {course.SecondsLeft} s left, {course.Bumps} bumps, stance {game.OpenField?.Player.Body.Stance}");
        ReadTheEnd("buoys", BuoyCourse.Var, "tr53_nicoleta_on_the_jetty");
    }

    void TheBellGlide(OpenMap carpathia)
    {
        if (carpathia.Marker(BellGlide.Start) is not { } start) { Console.WriteLine($"!! no marker {BellGlide.Start}"); return; }
        PutInOpenMap(carpathia, start.Pos, start.Yaw);
        game.Story.Set(BellGlide.WatchesFlag);
        game.Story.SetVar(BellGlide.Var, BellGlide.Under);
        Frames(3);
        if (game.Bells is not { } glide) { Console.WriteLine("!! the bell glide never began"); return; }
        System.Threading.Thread.Sleep(15000);
        Frames(2);
        Shot("tr60_on_the_first_tower");
        FromHere(1452, 12, 512, 1438, 11, 494, "tr60b_the_reed_tower");
        FromHere(1433, 20.5, 499.5, 1437.2, 18, 493, "tr60c_the_deck");
        FromHere(1470, 26, 520, 1410, 12, 460, "tr60d_the_towers");
        // A fall on purpose, off the deck with the wing shut: taken back up
        for (int f = 0; f < 60 * 12 && glide.Falls == 0; f++) SteeredFrames(new OpenInput(1, 0, Run: true), 1);
        for (int f = 0; f < 120 && game.BackUpTheTower; f++) Frames(1);
        Frames(30);
        Console.WriteLine($"  bells: after a fall ({glide.Falls}), at {game.OpenField!.Player.Pos}, deck {BellGlide.DeckUnder(game.OpenField.Player.Pos)}, {glide.SecondsLeft} s left");
        Shot("tr61_taken_back_up");
        int rung = 0, wing = -1, lifted = -1;
        for (int f = 0; f < 60 * (BellGlide.Seconds + 1) && !glide.Over; f++)
        {
            SteeredFrames(glide.Autopilot(game.OpenField!.Player.Pos, game.OpenField.Player.Body), 1);
            var p = game.OpenField.Player.Pos;
            if (glide.Flying && wing < rung && f % 60 == 40)
            {
                wing = rung;
                Shot($"tr{62 + rung * 3}_hop_{rung + 1}_the_wing_open");
                if (rung == 0)
                {
                    FromHere(p.MetresX + 5 * glide.Hz + 3 * glide.Hx, p.MetresY + 0.6, p.MetresZ - 5 * glide.Hx + 3 * glide.Hz, p.MetresX, p.MetresY + 1, p.MetresZ, "tr62b_the_flier");
                    FromHere(p.MetresX - 4 * glide.Hx, p.MetresY + 4, p.MetresZ - 4 * glide.Hz, p.MetresX, p.MetresY + 1, p.MetresZ, "tr62c_the_wing_from_over_it");
                }
            }
            if (glide.Rising && lifted < rung && f % 30 == 0) { lifted = rung; Shot($"tr{63 + rung * 3}_hop_{rung + 1}_in_the_warm_air"); }
            if (glide.Rung == rung || glide.Over) continue;
            rung = glide.Rung;
            Console.WriteLine($"  bells: {rung} at {BellGlide.Seconds - glide.TicksLeft / (double)OpenClock.TicksPerSecond:0.0} s, at {p}, {glide.Falls} falls");
            Frames(6);
            Shot($"tr{61 + rung * 3}_bell_{rung}");
        }
        Console.WriteLine($"  bells: {(glide.Won ? "all rung" : "not all rung")}, {glide.Rung} rung, {glide.SecondsLeft} s left, {glide.Falls} falls, stance {game.OpenField?.Player.Body.Stance}");
        ReadTheEnd("bells", BellGlide.Var, "tr80_pavel_below");
    }

    void TheSledgeRun(OpenMap carpathia)
    {
        if (carpathia.Marker(SledgeRide.Start) is not { } start) { Console.WriteLine($"!! no marker {SledgeRide.Start}"); return; }
        PutInOpenMap(carpathia, start.Pos, start.Yaw);
        game.Story.Set(SledgeRide.WatchesFlag);
        game.Story.SetVar(SledgeRide.Var, SledgeRide.Under);
        Frames(3);
        if (game.Sledge is not { } ride) { Console.WriteLine("!! the sledge run never began"); return; }
        System.Threading.Thread.Sleep(4000);
        Frames(2);
        Shot("tr20_the_sledge_at_the_rim");
        int passed = 0;
        for (int f = 0; f < 60 * (SledgeRide.Seconds + 1) && !ride.Over; f++)
        {
            SteeredFrames(ride.Autopilot(game.OpenField!.Player.Pos), 1);
            if (f == 60) Shot("tr21_down_the_path");
            if (ride.Next == passed || ride.Over) continue;
            passed = ride.Next;
            Console.WriteLine($"  sledge: gate {passed} at {SledgeRide.Seconds - ride.TicksLeft / (double)OpenClock.TicksPerSecond:0.0} s, {ride.Speed:0.0} m/s, lean {ride.Lean:0.00}, rise {ride.Rise:0.00}");
            Shot($"tr{21 + passed}_gate_{passed}");
        }
        Console.WriteLine($"  sledge: {(ride.Won ? "in time" : "not in time")}, {ride.SecondsLeft} s left, {ride.Bumps} walls; the script now: {game.ScriptNow}");
        Frames(30);
        Shot("tr32_at_the_bone");
        for (int i = 0; i < 60 && engine.ScriptRunning; i++) { InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null); Frames(20); }
        Console.WriteLine($"  sledge: afterwards on {game.Map.Name}, {SledgeRide.Var} {game.Story.Var(SledgeRide.Var)}");
    }

    void TheRoundUp(OpenMap carpathia)
    {
        if (carpathia.Marker(FlockDrive.Start) is not { } start) { Console.WriteLine($"!! no marker {FlockDrive.Start}"); return; }
        PutInOpenMap(carpathia, start.Pos, start.Yaw);
        game.Story.SetVar(FlockDrive.Var, FlockDrive.Under);
        Frames(2);
        if (game.Flock is not { } drive) { Console.WriteLine("!! the round-up never began"); return; }
        // (the lamb's and the pony's models and the cart are made in the background)
        while (!PokemonPlatinumEngine.Graphics.PokemonModels.TryGet(FlockDrive.Species, out _) || !PokemonPlatinumEngine.Graphics.PokemonModels.TryGet("Hutulmare", out _))
            System.Threading.Thread.Sleep(20);
        System.Threading.Thread.Sleep(3000);
        Frames(3);
        Shot("tr00_the_lambs_in_the_meadow");
        // A cart from its side, a drover and a pony with it
        var at = PokemonPlatinumEngine.OpenWorld.OpenVec.Of(drive.Carts[0].Pony);
        game.OpenView = (new System.Numerics.Vector3((float)at.X - 3.5f, (float)at.Y + 2.6f, (float)at.Z + 6.5f), new System.Numerics.Vector3((float)at.X + 0.6f, (float)at.Y + 0.9f, (float)at.Z + 0.6f));
        Frames(2);
        Shot("tr00b_a_cart");
        game.OpenView = null;
        int shot = 1;
        double told = drive.TicksLeft, next = 0;
        for (int f = 0; f < 60 * FlockDrive.Seconds / 2 && !drive.Over; f++)
        {
            SteeredFrames(drive.Autopilot(game.OpenField!.Player.Pos), 2);
            var outside = drive.Lambs.Where(l => !l.Home).ToList();
            if (outside.Count == 0) break;
            double x = outside.Average(l => l.Pos.MetresX), z = outside.Average(l => l.Pos.MetresZ);
            double along = drive.NearestOnTheRoad(x, z).Along;
            if (told - drive.TicksLeft >= 10 * OpenClock.TicksPerSecond)
            {
                told = drive.TicksLeft;
                var p = game.OpenField.Player.Pos;
                double spread = outside.Max(l => Math.Sqrt(Math.Pow(l.Pos.MetresX - x, 2) + Math.Pow(l.Pos.MetresZ - z, 2)));
                Console.WriteLine($"  flock: {FlockDrive.Seconds - drive.SecondsLeft,3} s, {drive.Home} home, the rest at {x:0.0}, {z:0.0} ({along:0} of {drive.RoadLength:0} m), within {spread:0.0} m, the player at {p.MetresX:0.0}, {p.MetresY:0.0}, {p.MetresZ:0.0}; carts at {string.Join(", ", drive.Carts.Select(c => $"{c.Along:0}{(c.Held ? " held" : "")}"))}");
            }
            if (along >= next && shot < 8)
            {
                Shot($"tr{shot:00}_the_drive_{along:000}m");
                shot++;
                next = along + drive.RoadLength / 8;
            }
        }
        Shot("tr08_at_the_fold");
        Console.WriteLine($"  flock: {(drive.Won ? "won" : "not won")} in {FlockDrive.Seconds - drive.SecondsLeft} s, {drive.Home} of {FlockDrive.Count} home; {string.Join("; ", drive.Lambs.Where(l => !l.Home).Select(l => $"lamb {l.Id} at {l.Pos}"))}");
        Frames(60);
        Shot("tr09_the_last_lamb_home");
        Console.WriteLine($"  flock: the script now: {game.ScriptNow}, {FlockDrive.Var} {game.Story.Var(FlockDrive.Var)}");
        for (int i = 0; i < 60 && engine.ScriptRunning; i++) { InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null); Frames(20); }
        Console.WriteLine($"  flock: afterwards on {game.Map.Name}, in an open map: {game.OpenField != null}");
    }
}
