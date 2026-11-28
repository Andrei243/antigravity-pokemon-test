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
    // kw19); then in Kalos a click on the ground, the ring and the walk under way and arrived, three times (kw21 to kw29).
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
        for (int i = 0; i < 600 && (game.State != GameState.Overworld || game.TransitionClosing); i++)
        {
            Frames(1);
            if (game.State == GameState.Overworld && game.ScriptNow != null) { InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null); }
        }
        // Whatever the arrival's own scene says read on
        for (int i = 0; i < 600 && (game.ScriptNow != null || game.State != GameState.Overworld); i++)
        {
            InputManager.Feed(i % 2 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None); Frames(1); InputManager.Feed(null);
        }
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
            for (int i = 0; i < 900 && (game.State != GameState.Overworld || game.TransitionClosing || game.ScriptNow != null); i++)
            {
                if (game.State == GameState.KitCrossing) game.KitCrossing.Press();
                InputManager.Feed(i % 2 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None); Frames(1); InputManager.Feed(null);
            }
        }
        game.TrainersLookOnArrival = false;
        game.LocationSign.Hide();
        Frames(30);
        var map = game.Map;
        for (int leg = 1; leg <= 3; leg++)
        {
            int px = game.Player.GridX, py = game.Player.GridY;
            var walker = new Walker(TravelMode.OnFoot, map.HeightAt(px, py));
            // A tile a few steps off whose whole way is quiet: no warp, trigger or grass on it, so the walk is seen to its end
            bool Quiet(int x, int y) => map.GetWarpAt(x, y) == null && !map.Triggers.Any(tr => tr.Covers(x, y)) && FreeMovement.Plain(map, x, y)
                && !TileBehaviors.HasEncounters(map.BehaviourAt(x, y));
            var goal = PokemonPlatinumEngine.Core.Autoplay.Policy.Reachable(map, px, py, walker, 7)
                .Where(t => Math.Abs(t.Y - py) <= 3 && Quiet(t.X, t.Y))
                .OrderByDescending(t => Math.Abs(t.X - px) + Math.Abs(t.Y - py) + (leg % 2 == 0 ? -t.X : t.X) * 0.01)
                .FirstOrDefault(t => ClickWalk.To(map, px, py, walker, t.X, t.Y) is { } w && w.Tiles.Skip(1).All(s => Quiet(s.X, s.Y)));
            if (goal == default) { Console.WriteLine($"!! kw2{leg}: no plain goal near {px},{py}"); break; }
            var on = game.PictureOf(goal.X, goal.Y)!.Value;
            var layout = new Vector2(on.X * GameEngine.VirtualWidth, on.Y * GameEngine.VirtualHeight);
            game.Point(PointerFrame.Over(layout, PointerButtons.Moved | PointerButtons.Click));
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
    }
}
