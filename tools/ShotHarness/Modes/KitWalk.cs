using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // ---------------------------------------------------------------- kitwalk (plan 30: the crossing's scene and FM11)

    // The body between kits and click to walk (kw*; not part of "all"; KITWALK_PART=crossing|click runs one): the boy in
    // the trail set crossing from Sinnoh into Kalos, the scene at each of its moments and the grown body arrived (kw01 to
    // kw09); the girl in the city set crossing back from Kalos into Sinnoh, the scene and the chibi body arrived (kw11 to
    // kw19), each closing (kw08, kw18); then in Kalos a click on the ground, the ring and the walk under way and arrived, three
    // times across the town and once in a room (kw21a to kw24c).
    // It prints the scene's phase and which body shows at each shot, and the walk's tiles.
    public void KitWalkMode()
    {
        string part = Environment.GetEnvironmentVariable("KITWALK_PART") ?? "";
        if (part is "" or "crossing") KitWalkCrossings();
        if (part is "" or "click") KitWalkClicks();
    }

    private void KitWalkCrossings()
    {
        // The boy in the trail set, Sinnoh to Kalos
        PlayerIdentity.Set(PlayerIdentity.Name, PlayerLook.Boy);
        PlayerIdentity.SetOutfit(ClothingDatabase.SetsFor(PlayerLook.Boy).First(s => s.Id == "trail").Outfit);
        Console.WriteLine($"kitwalk: crossing as {PlayerIdentity.Character}, kit here {engine.KitHere}");
        game.TravelTo(RegionDatabase.Kalos);
        ShootTheCrossing("kw0", "kalos");

        // The girl in the city set, Kalos back to Sinnoh
        PlayerIdentity.Set(PlayerIdentity.Name, PlayerLook.Girl);
        PlayerIdentity.SetOutfit(ClothingDatabase.SetsFor(PlayerLook.Girl).First(s => s.Id == "city").Outfit);
        Console.WriteLine($"kitwalk: crossing as {PlayerIdentity.Character}, kit here {engine.KitHere}");
        game.TravelTo(RegionDatabase.Sinnoh);
        ShootTheCrossing("kw1", "sinnoh");

        PlayerIdentity.Set(PlayerIdentity.Name, PlayerLook.Boy);
        PlayerIdentity.SetOutfit(null);
    }

    private void ShootTheCrossing(string prefix, string into)
    {
        for (int i = 0; i < 240 && game.State != GameState.KitCrossing; i++) Frames(1);
        var screen = game.KitCrossing;
        Console.WriteLine($"{prefix}: state {game.State}, from {screen.From} to {screen.To}, grows {screen.Grows}");
        if (game.State != GameState.KitCrossing) { Console.WriteLine("!! the crossing showed no scene"); return; }
        // The picture's fade still opening on the stage, then each moment by the scene's own clock
        var moments = new (float At, string Name)[]
        {
            (0.45f, "1_stand"), (1.55f, "2_gather"), (2.25f, "3_change_old"), (3.5f, "4_change_late"),
            (4.05f, "5_reveal"), (4.9f, "6_settle_wave"), (5.6f, "7_settle_caption")
        };
        foreach (var (at, name) in moments)
        {
            for (int i = 0; i < 600 && screen.IsActive && screen.Time < at; i++) Frames(1);
            if (!screen.IsActive) break;
            var look = screen.Look();
            Console.WriteLine($"{prefix}{name}: t {screen.Time:0.00}, phase {screen.Phase}, new {look.ShowsNew}, white {look.White:0.00}, caption {look.Caption:0.00}");
            Shot($"{prefix}{name}");
        }
        // The scene over, the picture closing on its last moment
        for (int i = 0; i < 120 && screen.IsActive; i++) Frames(1);
        Frames(8);
        Console.WriteLine($"{prefix}8: state {game.State}, closing {game.TransitionClosing}");
        Shot($"{prefix}8_closing");
        ReadOnTheArrival();
        game.LocationSign.Hide();
        Frames(60);
        Console.WriteLine($"{prefix}9: arrived in {engine.Here.Id} on {game.Map.Name} {game.Player.GridX},{game.Player.GridY}, kit {engine.KitHere}");
        Shot($"{prefix}9_arrived_{into}");
    }

    private void KitWalkClicks()
    {
        if (engine.Here.Id != RegionDatabase.Kalos)
        {
            game.TravelTo(RegionDatabase.Kalos);
            for (int i = 0; i < 300 && game.State != GameState.Overworld; i++) { if (game.State == GameState.KitCrossing) game.KitCrossing.Press(); Frames(1); }
            ReadOnTheArrival();
        }
        game.TrainersLookOnArrival = false;
        game.LocationSign.Hide();
        Frames(30);
        var map = game.Map;
        int startX = game.Player.GridX, startY = game.Player.GridY;
        for (int leg = 1; leg <= 4; leg++)
        {
            // The last leg in a room: the door the player stands by, its plan's frame held against the scene's
            if (leg == 4)
            {
                var door = map.Warps.Where(w => !w.Shut && MapDatabase.Get(w.TargetMap).IsIndoors).OrderBy(w => Math.Abs(w.SourceX - game.Player.GridX) + Math.Abs(w.SourceY - game.Player.GridY)).FirstOrDefault();
                if (door == null) break;
                game.Place(MapDatabase.Get(door.TargetMap), door.TargetX, door.TargetY, Direction.Up);
                game.ArriveOnMap();
                ReadOnTheArrival();
                game.LocationSign.Hide();
                Frames(30);
                map = game.Map;
                var (of, scene) = game.RoomFrames;
                Console.WriteLine($"kw24: in {map.Name} at {game.Player.GridX},{game.Player.GridY}, the room's frame from its plan {of}, from its scene {scene}");
                (startX, startY) = (game.Player.GridX, game.Player.GridY);
            }
            int px = game.Player.GridX, py = game.Player.GridY;
            var walker = new Walker(TravelMode.OnFoot, map.HeightAt(px, py));
            // A tile a few steps off whose whole way is quiet: no warp, trigger or grass on it, so the walk is seen to its end
            bool Quiet(int x, int y) => map.GetWarpAt(x, y) == null && !map.Triggers.Any(tr => tr.Covers(x, y)) && FreeMovement.Plain(map, x, y)
                && !TileBehaviors.HasEncounters(map.BehaviourAt(x, y));
            // Further from where the clicks began each time, so the legs cross the town
            var goal = PokemonPlatinumEngine.Core.Autoplay.Policy.Reachable(map, px, py, walker, 7)
                .Where(t => Math.Abs(t.Y - py) <= 3 && Quiet(t.X, t.Y))
                .OrderByDescending(t => Math.Abs(t.X - startX) + Math.Abs(t.Y - startY)).ThenBy(t => t.Y).ThenBy(t => t.X)
                .FirstOrDefault(t => ClickWalk.To(map, px, py, walker, t.X, t.Y) is { } w && w.Tiles.Skip(1).All(s => Quiet(s.X, s.Y)));
            if (goal == default) { Console.WriteLine($"!! kw2{leg}: no plain goal near {px},{py}"); break; }
            // (through the canvas the window gives the picture: 16:9 under the harness's own window, another shape under SHOTS_WINDOW)
            var canvas = PokemonPlatinumEngine.Graphics.Canvas2D.Layout;
            var on = game.PictureOf(goal.X, goal.Y, canvas)!.Value;
            var layout = GameEngine.Driver.LayoutOf(on, canvas);
            game.Point(PointerFrame.Over(layout, PointerButtons.Moved | PointerButtons.Click).On(canvas));
            Frames(1);
            var walk = game.ClickWalk;
            Console.WriteLine($"kw2{leg}: from {px},{py} clicked {goal.X},{goal.Y} at {layout.X:0},{layout.Y:0}: walk {(walk == null ? "none" : string.Join(" ", walk.Tiles.Select(t => $"{t.X},{t.Y}")))}");
            Frames(5);
            Shot($"kw2{leg}a_clicked");
            for (int i = 0; i < 20 && game.ClickWalk != null; i++) Frames(1);
            Shot($"kw2{leg}b_walking");
            for (int i = 0; i < 600 && game.ClickWalk != null; i++) Frames(1);
            Frames(20);
            Console.WriteLine($"kw2{leg}: arrived at {game.Player.GridX},{game.Player.GridY} (goal {goal.X},{goal.Y}), ended {game.ClickWalkEnded}");
            Shot($"kw2{leg}c_arrived");
        }
        // Last, the Trainer Card in a grown region: the player's grown bust on its plate (wave 133), once its rig is made
        game.State = GameState.Overworld;
        game.ChooseFromStartMenu(StartMenuChoice.Trainer);
        for (int i = 0; i < 240 && !game.CardBustReady; i++) Frames(1);
        Frames(30);
        Console.WriteLine($"kw25: the card's bust {(game.CardBustReady ? "rendered" : "!! not rendered")}, grown {game.CardNow.Grown}");
        Shot("kw25_card_grown_bust");
    }
}

partial class Harness
{
    // Whatever the arrival's own scene says read on, a keyboard for a crossed-in region's rival answered with its OK
    private void ReadOnTheArrival()
    {
        // Until the field has been quiet for half a second: a place's arrival can begin its scene a few frames in
        for (int i = 0, quiet = 0; i < 1500 && quiet < 30; i++)
        {
            if (game.ScriptNow == null && game.State == GameState.Overworld) { quiet++; Frames(1); continue; }
            quiet = 0;
            if (game.State == GameState.KitCrossing) game.KitCrossing.Press();
            if (game.State == GameState.RivalNaming && game.RivalNaming.IsActive)
            {
                game.RivalNaming.ToDone();
                game.RivalNaming.Confirm();
                Frames(1);
                continue;
            }
            InputManager.Feed(i % 2 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None); Frames(1); InputManager.Feed(null);
        }
    }
}
