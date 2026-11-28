using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    /// <summary>
    /// Galar's Rotom Bike (rulings, "The Rotom Bike"; style guide, "Open world", "The Rotom Bike"), the <c>galar</c> mode's
    /// part (<c>GALAR_FROM=bike</c> alone): the bike stood on the Wild Area's meet-up spot from behind and the side,
    /// ridden along and boosted, after dark, and over Route 9's bay with its water kit, put on by the water's edge and
    /// taken off on the far shore (<c>gb00</c> to <c>gb08</c>). It prints what each drew of the bike and its rider.
    /// </summary>
    void GalarBike(OpenMap galar)
    {
        if (ItemDatabase.Get(BikeRules.Item) is { } bike && game.Bag.GetQuantity(bike) == 0) game.Bag.AddItem(bike, 1);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;
        PokemonPlatinumEngine.Graphics.OpenWorld.RotomBikeArt.Get();

        static ActionFrame Steer(int x, int y, bool run = false)
        {
            var held = ActionFrame.Stick((sbyte)x, (sbyte)y);
            uint down = held.Down | (run ? 1u << (int)GameAction.Run : 0u);
            return new ActionFrame(down, 0) { MoveX = (sbyte)x, MoveY = (sbyte)y };
        }
        void Hold(ActionFrame frame, int frames)
        {
            for (int f = 0; f < frames; f++)
            {
                InputManager.Feed(frame);
                Frames(1);
            }
            InputManager.Feed(null);
        }
        void Tell(string name)
        {
            if (!Wanted(name)) return;
            Shot(name);
            TellOpenShot(name);
            Console.WriteLine($"    on the bike: {game.OpenCycling}, drawn {game.BikeDrawn}, script {game.ScriptNow ?? "none"}; {game.BikeTold ?? "!! no bike drawn"}");
        }
        void GetOn()
        {
            if (!game.ToggleBike()) Console.WriteLine("  !! the bike refused: " + game.WhyNotBike);
            Frames(4);
        }

        // On the meet-up spot's open grass, the bike stood still, from behind and turned to its side
        var meetup = galar.Marker("wild_area_meetup") ?? galar.Marker("wild_area_station");
        if (meetup == null) { Console.WriteLine("!! Galar has no meet-up spot's marker"); return; }
        double mx = meetup.Pos.X / 1000.0, mz = meetup.Pos.Z / 1000.0;
        PutInLab(galar, OnLabGround(galar, mx, mz, 200, -200), 90, 90);
        GetOn();
        Frames(20);
        Tell("gb00_bike_standing");
        game.OpenCamera.Face(180 * Math.PI / 180);
        game.SettleOpenView();
        Frames(10);
        Tell("gb01_bike_side");
        game.OpenCamera.Face(270 * Math.PI / 180);
        game.SettleOpenView();
        Frames(10);
        Tell("gb01b_bike_front");

        // Ridden east, then boosted with the run button: the crank and the wheels turning
        game.OpenCamera.Face(90 * Math.PI / 180);
        game.SettleOpenView();
        int x0 = game.OpenPlayer!.Pos.X;
        Hold(Steer(127, 0), 60);
        Console.WriteLine($"  a second ridden: {(game.OpenPlayer!.Pos.X - x0) / 1000.0:0.00} m");
        Tell("gb02_bike_riding");
        game.OpenCamera.Face(180 * Math.PI / 180);
        Hold(Steer(127, 0), 30);
        Tell("gb02b_bike_riding_side");
        x0 = game.OpenPlayer!.Pos.X;
        Hold(Steer(127, 0, run: true), 60);
        Console.WriteLine($"  a second boosted: {(game.OpenPlayer!.Pos.X - x0) / 1000.0:0.00} m");
        Tell("gb03_bike_boost");

        // After dark, the lamp lit
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        game.OpenCamera.Face(250 * Math.PI / 180);
        game.SettleOpenView();
        Frames(20);
        Tell("gb04_bike_night");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // Off by the key, on foot again
        if (!game.ToggleBike()) Console.WriteLine("  !! couldn't get off: " + game.WhyNotBike);
        Frames(10);
        Tell("gb05_off_the_bike");

        // Route 9's bay: a walker without the kit stops at the edge; with it, the bike takes them over and off on the far shore
        game.Story.Unset(OpenGrants.BikeWaterFlag);
        PutInLab(galar, OnLabGround(galar, 34, -1470, 30, 10), 270, 270);
        for (int f = 0; f < 60 * 12 && !game.OpenField!.Player.Body.StoppedAtWater; f++) Hold(Steer(-127, 0, run: true), 1);
        Hold(Steer(-127, 0, run: true), 30);
        Console.WriteLine($"  without the kit the walker stopped at x {game.OpenPlayer!.Pos.MetresX:0.0} ({game.OpenPlayer.Body.Stance}), on the bike {game.OpenCycling}");
        Tell("gb06_bay_edge_no_kit");
        game.Story.Set(OpenGrants.BikeWaterFlag);
        Hold(Steer(-127, 0), 90);
        Console.WriteLine($"  with the kit: {game.Toast.Message}, at x {game.OpenPlayer!.Pos.MetresX:0.0} ({game.OpenPlayer.Body.Stance}), on the bike {game.OpenCycling}");
        Tell("gb07_bike_on_the_water");
        game.OpenCamera.Face(0);
        game.SettleOpenView();
        Frames(10);
        Tell("gb07b_bike_on_the_water_side");
        for (int f = 0; f < 60 * 30 && (game.OpenCycling || game.OpenPlayer!.Body.Stance == OpenStance.Swimming); f++) Hold(Steer(-127, 0), 1);
        Console.WriteLine($"  over the bay: at x {game.OpenPlayer!.Pos.MetresX:0.0}, {game.OpenPlayer.Body.Stance}, on the bike {game.OpenCycling}");
        Hold(Steer(-127, 0), 20);
        Tell("gb08_far_shore");
    }
}
