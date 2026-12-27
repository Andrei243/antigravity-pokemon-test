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
    /// Plan 46's trials in the open (not part of <c>all</c>; <c>TRIALS_PART=flock</c> or <c>sledge</c> runs one): Vasile's round-up (CP21)
    /// on Route 4, driven by the drive's own autopilot through the game's own frames, from the marker its script puts the
    /// player on to the script the game starts at its end: the lambs in the meadow, the first cart, the bends, the square
    /// and the fold (tr00 to tr09). It prints where the flock has come every ten seconds and how the drive ended.
    /// Then Viorica's sledge run (CP22) the same way: the sledge at the rim, each gate as it is passed, the bone and her word
    /// (tr20 to tr33), each gate's time and speed printed.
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
    }

    /// <summary>A frame of the open field steered by a trial's autopilot: the stick's tilt and the run button, as a player's.</summary>
    void SteeredFrames(OpenInput input, int frames)
    {
        var tilt = ActionFrame.Stick((sbyte)Math.Round(input.StickX * 127), (sbyte)Math.Round(input.StickZ * 127));
        InputManager.Feed(input.Run ? tilt with { Down = tilt.Down | ActionFrame.Press(GameAction.Run).Down } : tilt);
        Frames(frames);
        InputManager.Feed(null);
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
