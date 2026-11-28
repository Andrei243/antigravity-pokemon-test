using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // ---------------------------------------------------------------- the Floccesy Reserve (plan 38 · EX9; EXPLORE_PART=reserve)

    // A Champion of Unova's game: the warden on Floccesy Ranch (ex90), the gate's room with its attendant and ranger
    // (ex91), the Meadow with one of each object set down twenty days ago (ex92), the ranger's arranging screen over it
    // (ex93), and a Safari Game bought at the counter, a Pokemon met in the Meadow's grass at its menu (ex94). Everything
    // through the game's own scripts and screens.
    private void ExploreReserve()
    {
        engine.NewGameRegion = RegionDatabase.Unova;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.TrainersLookOnArrival = false;
        game.Story.Set("UnovaHallOfFame");
        game.Money = 5000;
        game.Party.Clear();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Samurott")!, 70));

        // Reads the box on, answering each question with the answers given (the first once they run out)
        void Read(Func<bool>? stop = null, params int[] answers)
        {
            int asked = 0;
            for (int i = 0; i < 2400 && (engine.ScriptRunning || game.Dialogue.IsActive || engine.Choice.IsOpen || game.State == GameState.Dialogue); i++)
            {
                if (stop?.Invoke() == true) return;
                if (engine.Choice.IsOpen)
                {
                    Frames(20);
                    int answer = asked < answers.Length ? answers[asked] : 0;
                    asked++;
                    for (int k = 0; k < answer; k++) engine.Choice.Move(1);
                    engine.Choice.Confirm(); Frames(4);
                    continue;
                }
                if (!game.Dialogue.IsActive) { Frames(1); continue; }
                game.Dialogue.FinishLine(); Frames(2);
                if (engine.Choice.IsOpen) continue;
                game.Dialogue.Advance(); Frames(2);
            }
        }

        // ex90: the warden on the ranch, spoken to
        var ranch = MapDatabase.Get("FloccesyRanch");
        At("FloccesyRanch", 49, 40, Direction.Right);
        game.ArriveOnMap();
        Frames(30);
        game.LocationSign.Hide();
        var warden = ranch.NPCs.FirstOrDefault(n => n.Script == "ReserveWarden");
        Console.WriteLine(warden == null ? "!! the warden isn't on the ranch" : $"explore: the warden at {warden.GridX},{warden.GridY}");
        Frames(20);
        game.Interact();
        Frames(30);
        game.Dialogue.FinishLine();
        Frames(10);
        Shot("ex90_warden");
        Read();
        Frames(60);
        Console.WriteLine($"explore: the warden brought the player to {game.Map.Name} {game.Player.GridX},{game.Player.GridY}");

        // ex91: the gate's room
        At(UnovaReserve.GateMap, 5, 6, Direction.Up);
        game.LocationSign.Hide();
        Frames(60);
        Shot("ex91_gate");

        // ex92: one of each object set down in the Meadow twenty days ago, and the grounds seen from its middle
        var zone = MapDatabase.Get(UnovaReserve.ZoneMap);
        var meadow = UnovaReserve.Grounds[0];
        var bounds = meadow.Bounds;
        int today = ApricornBox.DayOf(GameClock.Today);
        var placed = new List<PlacedSafariObject>();
        var taken = new HashSet<(int, int)>();
        int cx = bounds.X + bounds.Width / 2, cy = bounds.Y + bounds.Height / 2;
        var tiles = Enumerable.Range(bounds.Y, bounds.Height).SelectMany(y => Enumerable.Range(bounds.X, bounds.Width).Select(x => (x, y)))
            .OrderBy(t => Math.Abs(t.x - cx) + Math.Abs(t.y - cy)).ThenBy(t => t.y).ThenBy(t => t.x).ToList();
        bool Floor(int x, int y) => SafariObjects.FloorAt(zone, bounds, x, y, UnovaReserve.ArrivalX, UnovaReserve.ArrivalY);
        foreach (var type in SafariObjects.Catalogue)
            foreach (var (x, y) in tiles)
            {
                bool fits = true;
                for (int dy = -1; dy <= type.Depth && fits; dy++)
                    for (int dx = -1; dx <= type.Width && fits; dx++)
                        if (taken.Contains((x + dx, y + dy))) fits = false;
                for (int dy = 0; dy < type.Depth && fits; dy++)
                    for (int dx = 0; dx < type.Width && fits; dx++)
                        if (!Floor(x + dx, y + dy)) fits = false;
                if (!fits) continue;
                for (int dy = 0; dy < type.Depth; dy++)
                    for (int dx = 0; dx < type.Width; dx++) taken.Add((x + dx, y + dy));
                placed.Add(new PlacedSafariObject { Type = type.Id, X = x, Y = y, Day = today - 20 });
                break;
            }
        foreach (var (x, y) in tiles.Where(t => !taken.Contains(t) && Floor(t.x, t.y)).Take(5))
            placed.Add(new PlacedSafariObject { Type = SafariObjects.Catalogue.Single(t => t.Key == "haystack").Id, X = x, Y = y, Day = today - 20 });
        game.SafariObjects.Set(meadow.Key, placed);
        game.LayOutSafariObjects(UnovaReserve.ZoneMap);
        foreach (var o in placed) Console.WriteLine($"explore: object {SafariObjects.TypeOf(o.Type)?.Key} at {o.X},{o.Y}");
        // (a tile with nothing standing on it or behind it, so the player hides no object)
        var (px, py) = tiles.Where(t => t.y > cy + 1 && !taken.Contains(t) && !taken.Contains((t.x, t.y + 1)) && zone.IsWalkable(t.x, t.y))
            .OrderBy(t => Math.Abs(t.x - cx) + Math.Abs(t.y - (cy + 4))).First();
        At(UnovaReserve.ZoneMap, px, py, Direction.Up);
        game.LocationSign.Hide();
        Frames(60);
        Shot("ex92_meadow_objects");

        // ex93: the ranger's arranging screen over the Meadow (the thirteenth of the places that may be arranged)
        game.ArrangeSafari(SafariObjects.AreaKeys.Length);
        Frames(30);
        Shot("ex93_arranging");
        game.Decoration.Close();
        Frames(4);
        game.State = GameState.Overworld;

        // ex94: a game bought at the counter, and a Pokemon met in the Meadow's grass at its menu
        At(UnovaReserve.GateMap, 3, 4, Direction.Left);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        Frames(10);
        Read();
        Frames(120);
        Console.WriteLine($"explore: the game on {game.Safari.Active}, {game.Safari.Balls} balls and {game.Safari.Steps} steps, money {game.Money}, in {game.Map.Name} at {game.Player.GridX},{game.Player.GridY}");
        var moment = game.EncounterMomentNow();
        var table = UnovaReserve.Table(bounds.X + 2, bounds.Y + 2, moment);
        Console.WriteLine($"explore: the Meadow's grass now: {string.Join(", ", table.Select(e => $"{e.SpeciesName} {e.MinLevel}"))}");
        game.StartWildBattle(table[0]);
        for (int i = 0; i < 900 && game.State != GameState.Battle; i++) Frames(1);
        if (game.Battle is { } battle)
        {
            ToMainMenu(battle);
            Shot("ex94_safari_battle");
            Console.WriteLine($"explore: met {battle.EnemyPokemon.Species.Name} level {battle.EnemyPokemon.Level}, a {battle.Kind} battle");
        }
        else Console.WriteLine("  !! no battle began");
    }
}
