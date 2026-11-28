using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // ---------------------------------------------------------------- plan 43 · LF8: neighbours, flags and the home's rank

    // LIFESTYLE_PART=neighbours (not part of the whole mode): with a home of the player's own at Sinnoh's first spot, a
    // neighbour's way in with its pennant from outside (lf80a_neighbour_way_in), their room with them and their flag over
    // the PC (lf80_neighbour_base), their battle at its menu (lf81_neighbour_battle), their room once the flag is won
    // (lf82_flag_taken), home with the second rank's flag over the PC (lf83_home_rank); then each of today's neighbours'
    // rooms with their flag (lf84_neighbour_<n>_<kind>) and the home laid in a room of each of the six kinds with its rank's
    // flag (lf85_home_flag_<kind>). It prints who is met where, the flags and the rank.
    private void LifestyleNeighbours()
    {
        var region = RegionDatabase.Get(RegionDatabase.Sinnoh)!;
        var sinnoh = MapDatabase.Get("Sinnoh");
        game.TrainersLookOnArrival = false;
        // A lead that wins
        var lead = new Pokemon(PokemonDatabase.Get("Garchomp")!, 100);
        lead.Moves.Clear();
        lead.Moves.Add(new Move(MoveDatabase.Get("Dragon Claw")!));
        game.Party.Insert(0, lead);

        var own = sinnoh.SecretBaseSpots.OrderBy(s => s.Key.X).ThenBy(s => s.Key.Y).First();
        var (ox, oy) = Before(sinnoh, own.Key.X, own.Key.Y);
        game.SecretBaseSet(new SecretBaseSave { Id = own.Value, Map = "Sinnoh", X = own.Key.X, Y = own.Key.Y, OutX = ox, OutY = oy });
        game.HomeFlags.Load(new HomeFlagsSave { Flags = 2 });
        var today = game.NeighboursIn(region);
        Console.WriteLine($"lf80: {today.Count} neighbours today: " + string.Join(", ", today.Select(n => $"{n.Person.Name} at {n.Spot.Map} {n.Spot.X},{n.Spot.Y} ({n.Room.Kind})")));
        var neighbour = today.FirstOrDefault(n => n.Spot.Map == "Sinnoh");
        if (neighbour == null) { Console.WriteLine("!! no neighbour in Sinnoh today"); return; }

        // Their way in, its pennant, from a little to the side (from straight before it the player's head hides it)
        var (bx, by) = Before(sinnoh, neighbour.Spot.X, neighbour.Spot.Y);
        var side = new[] { (bx + 2, by + 1), (bx - 2, by + 1), (bx + 2, by), (bx - 2, by) }.FirstOrDefault(t => sinnoh.IsWalkable(t.Item1, t.Item2), (bx, by + 1));
        At("Sinnoh", side.Item1, side.Item2, side.Item1 > bx ? Direction.Left : side.Item1 < bx ? Direction.Right : Direction.Up);
        game.LocationSign.Hide();
        game.KeepTheBaseEntrance();
        Frames(30);
        Shot("lf80a_neighbour_way_in");

        // Visited
        game.Place(sinnoh, bx, by, FacingTo(bx, by, neighbour.Spot.X, neighbour.Spot.Y));
        game.Interact();
        NeighbourPress(() => game.Map.Name == neighbour.Room.Map && game.State == GameState.Overworld && game.ScriptNow == null, "their room");
        game.LocationSign.Hide();
        Frames(30);
        var person = game.Map.NPCs.FirstOrDefault(n => n.Script == FieldScripts.Neighbour);
        Console.WriteLine($"lf80: in {game.Map.Name}, {person?.Name} at {person?.GridX},{person?.GridY}, their flag {game.Map.Props.Any(p => p.Type == PropType.HomeFlag && p.Model == "neighbour")}, pieces {game.Map.Props.Count(p => p.Type == PropType.Decoration)}");
        Shot("lf80_neighbour_base");
        if (person == null) { Console.WriteLine("!! nobody in their room"); return; }

        // Their battle, won
        var (sx, sy) = Before(game.Map, person.GridX, person.GridY);
        game.Place(game.Map, sx, sy, FacingTo(sx, sy, person.GridX, person.GridY));
        game.Interact();
        bool shot = false;
        for (int i = 0; i < 6000 && !(game.HomeFlags.Flags == 3 && game.State == GameState.Overworld && game.ScriptNow == null); i++)
        {
            if (game.State == GameState.Battle)
            {
                Skip(1.0);
                ToMainMenu(game.Battle);
                if (!shot) { Shot("lf81_neighbour_battle"); shot = true; }
                NeighbourWin();
                continue;
            }
            NeighbourStep();
        }
        game.LocationSign.Hide();
        Frames(30);
        Console.WriteLine($"lf82: flags {game.HomeFlags.Flags}, rank {game.HomeFlags.Rank} ({game.HomeFlags.Pieces} pieces), their flag left {game.Map.Props.Any(p => p.Type == PropType.HomeFlag)}");
        Shot("lf82_flag_taken");

        // Home, the second rank's flag over its PC
        engine.SecretBaseAct("enter");
        var home = game.SecretBase!.Layout!.Map;
        NeighbourPress(() => game.Map.Name == home && game.State == GameState.Overworld && game.ScriptNow == null, "home");
        StandBeforeThePc();
        Console.WriteLine($"lf83: home {home}, rank flag {game.Map.Props.FirstOrDefault(p => p.Type == PropType.HomeFlag)?.Model}");
        Shot("lf83_home_rank");

        // Each neighbour's room with their flag, then the home in each kind of room with its rank's
        int n = 0;
        foreach (var other in today)
        {
            if (other == neighbour) continue;
            var map = MapDatabase.Get(other.Spot.Map);
            var (ax, ay) = Before(map, other.Spot.X, other.Spot.Y);
            game.Place(map, ax, ay, FacingTo(ax, ay, other.Spot.X, other.Spot.Y));
            game.ArriveOnMap();
            NeighbourPress(() => game.State == GameState.Overworld && game.ScriptNow == null, "arrived");
            game.Interact();
            NeighbourPress(() => game.Map.Name == other.Room.Map && game.State == GameState.Overworld && game.ScriptNow == null, "a neighbour's room", 900);
            if (game.Map.Name != other.Room.Map) continue;
            StandBeforeThePc();
            Console.WriteLine($"lf84: {other.Person.Name} in {game.Map.Name} ({other.Room.Kind}), flag {game.Map.Props.Any(p => p.Type == PropType.HomeFlag && p.Model == "neighbour")}");
            Shot($"lf84_neighbour_{n++}_{other.Room.Kind}");
        }
        foreach (var kind in new[] { SecretBaseKind.RedCave, SecretBaseKind.BrownCave, SecretBaseKind.BlueCave, SecretBaseKind.YellowCave, SecretBaseKind.Tree, SecretBaseKind.Shrub })
        {
            var room = SecretBaseLayouts.All.First(l => l.Kind == kind);
            var at = game.SecretBase!;
            game.SecretBaseSet(new SecretBaseSave { Id = room.Group * 10 + 1, Map = at.Map, X = at.X, Y = at.Y, OutX = at.OutX, OutY = at.OutY });
            engine.SecretBaseAct("enter");
            NeighbourPress(() => game.Map.Name == room.Map && game.State == GameState.Overworld && game.ScriptNow == null, "the home of a kind");
            StandBeforeThePc();
            Console.WriteLine($"lf85: {room.Map} ({kind}), flag {game.Map.Props.FirstOrDefault(p => p.Type == PropType.HomeFlag)?.Model}");
            Shot($"lf85_home_flag_{kind}");
        }
        game.SecretBaseSet(null);
        game.Party.Remove(lead);
    }

    // The player two tiles before the room's PC, facing it, so the flag over it is in view
    private void StandBeforeThePc()
    {
        var layout = SecretBaseLayouts.OfMap(game.Map.Name);
        if (layout != null && game.Map.IsWalkable(layout.PcFrontX, layout.PcFrontY + 1))
            game.Place(game.Map, layout.PcFrontX, layout.PcFrontY + 1, Direction.Up);
        game.LocationSign.Hide();
        Frames(30);
    }

    private void NeighbourPress(Func<bool> until, string what, int most = 3000)
    {
        for (int i = 0; i < most && !until(); i++) NeighbourStep();
        if (!until()) Console.WriteLine($"  !! never came to {what}");
    }

    // A frame on: a question answered with its first answer, a line read on
    private void NeighbourStep()
    {
        if (engine.Choice.IsOpen) { Frames(6); engine.Choice.Confirm(); Frames(2); return; }
        if (game.Dialogue.IsActive) { game.Dialogue.FinishLine(); Frames(2); game.Dialogue.Advance(); Frames(2); return; }
        Frames(1);
    }

    private void NeighbourWin()
    {
        var fight = game.Battle;
        for (int guard = 0; guard < 400 && !fight.IsBattleOver; guard++)
        {
            if (fight.HUD.MenuState == BattleMenuState.Main)
            {
                foreach (var slot in fight.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                if (fight.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                if (fight.PlayerPokemon is { } mine) mine.CurrentHP = mine.MaxHP;
                fight.SelectMainMenuOption(0);
                fight.SelectMove(0);
                if (fight.HUD.MenuState == BattleMenuState.SelectTarget) fight.SelectTarget(0);
            }
            else Confirm(fight);
            Skip(0.5);
        }
        for (int i = 0; i < 1500 && !FieldAgain(); i++) Frames(1);
    }
}
