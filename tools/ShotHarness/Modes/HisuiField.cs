using System;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    /// <summary>
    /// Hisui's open areas and catching from the field (plan 23 · Z18; not part of <c>all</c>): the Fieldlands Camp's trial
    /// scene (<c>wh10</c>), the camp (<c>wh11</c>), the Obsidian Fieldlands with its Pokémon in sight (<c>wh12</c>), a ball
    /// thrown at a Bidoof's back in flight, wobbling and held (<c>wh13</c> to <c>wh15</c>, with the flash close up as
    /// <c>l82_field_catch</c>), one that breaks free and runs (<c>l83_field_catch_flees</c>), an alpha (<c>wh16</c>), a
    /// Gigaton Ball short of its mark (<c>wh17</c>) and the trial passed (<c>wh18</c>). It prints what each throw came to.
    /// </summary>
    public void HisuiFieldMode()
    {
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        var story = game.Story;
        story.SetVar("VAR_HISUI_STORY", 7);
        story.Set("FLAG_HAS_POKEDEX");
        if (game.Party.Count == 0) game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 6));
        Frames(20);

        void ReadOn(string? shotAt = null, int at = -1, int most = 1200)
        {
            int line = 0;
            for (int i = 0; i < most && (engine.ScriptRunning || game.Dialogue.IsActive || game.State == GameState.Dialogue); i++)
            {
                // A question is answered with its first answer, yes
                if (engine.Choice.IsOpen) { Frames(6); engine.Choice.Confirm(); Frames(2); continue; }
                if (game.Dialogue.IsActive)
                {
                    game.Dialogue.FinishLine();
                    Frames(3);
                    if (shotAt != null && line == at) Shot(shotAt);
                    line++;
                    game.Dialogue.Advance();
                }
                Frames(2);
            }
        }

        // ---- The front gate's guards see the player through, and arriving at the camp sets the trial
        At("JubilifeVillage", 47, 11, Direction.Up);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        Frames(4);
        Shot("wh09_front_gate");
        ReadOn();
        for (int i = 0; i < 240 && game.Map.Name != "ObsidianFieldlands"; i++) Frames(1);
        Console.WriteLine($"gate: now on {game.Map.Name} at {game.Player.GridX},{game.Player.GridY}");
        Frames(10);
        ReadOn("wh10_camp_trial", 4);
        Console.WriteLine($"camp: VAR_HISUI_STORY {story.Var("VAR_HISUI_STORY")}, trial waits for {story.Var("VAR_HISUI_TRIAL_TO")}, Poké Balls {game.Bag.GetQuantity(ItemDatabase.Get("Poké Ball")!)}");
        game.LocationSign.Hide();
        At("ObsidianFieldlands", 48, 80, Direction.Down);
        Frames(20);
        Shot("wh11_fieldlands_camp");

        // ---- The meadows with their Pokémon in sight
        At("ObsidianFieldlands", 47, 66, Direction.Up);
        game.LocationSign.Hide();
        Frames(240);
        Console.WriteLine($"fieldlands: {game.WildInSight.All.Count} in sight: {string.Join(", ", game.WildInSight.All.Select(w => $"{w.Pokemon.Species.Name} {w.Pokemon.Level} at {w.Body.GridX},{w.Body.GridY}"))}; throw here {game.FieldCatchHere}");
        Shot("wh12_fieldlands_in_sight");

        // Clears whoever stands in sight, so each throw is at the one stood for it
        void ClearSight()
        {
            foreach (var w in game.WildInSight.All.ToList()) game.WildInSight.Remove(w, (b, on) => { if (!on) game.Map.NPCs.Remove(b); });
        }
        // A seed under which a throw at this Pokémon comes to what is wanted (the same draws the engine makes)
        void SeedFor(Pokemon target, string ball, int distance, bool unaware, bool alpha, Func<FieldThrowResult, bool> wanted)
        {
            for (int s = 0; s < 5000; s++)
            {
                var r = FieldCatch.Throw(target, ItemDatabase.Get(ball)!, distance, unaware, alpha, true, new Random(s), new BattleConditions(), Ruleset.Current, game.Party.Members.FirstOrDefault());
                if (!wanted(r)) continue;
                game.FieldRandom = new Random(s);
                return;
            }
            Console.WriteLine("  !! no seed gave the throw wanted");
        }
        void ThrowAndWatch(string? flight, string? wobble, string? end, string? flash = null)
        {
            if (!game.ThrowFromTheField()) { Console.WriteLine("  !! the throw was refused"); return; }
            var show = game.FieldThrow!;
            Console.WriteLine($"  throw: {show.Ball} {show.Result.End} shakes {show.Result.Shakes} escape {show.Result.Escape}, {show.Duration:0.00} s");
            int f = 0;
            void To(float t) { while (game.FieldThrow != null && show.Time < t && f++ < 900) Frames(1); }
            if (flight != null) { To(show.FlightTime * 0.55f); Shot(flight); }
            if (flash != null) { To(show.FlightTime + 0.03f); ShotCrop(flash, 760, 300, 400, 300, 2); }
            if (wobble != null) { To(show.FlightTime + FieldThrowShow.OpenTime + 0.2f); Shot(wobble); }
            if (end != null) { To(show.Duration - 0.25f); Shot(end); }
            while (game.FieldThrow != null && f++ < 900) Frames(1);
            Frames(4);
            Console.WriteLine($"  after: {game.LastFieldThrow}; caught {game.LastFieldCatch?.Species.Name ?? "-"}; team {game.Party.Count}; field caught {game.Statistics.Get(Statistics.FieldCatches)}");
        }

        // ---- A Bidoof with its back to the player, three tiles ahead: caught
        ClearSight();
        At("ObsidianFieldlands", 46, 60, Direction.Up);
        game.LocationSign.Hide();
        var bidoof = game.StandWild("Bidoof", 3, 46, 57, Direction.Up);
        Frames(30);
        SeedFor(bidoof.Pokemon, "Poké Ball", 3, true, false, r => r.End == FieldThrowEnd.Caught && r.Shakes == 4);
        ThrowAndWatch("wh13_throw_flight", "wh14_throw_wobble", "wh15_throw_caught", "l82_field_catch");

        // ---- A Starly facing the player breaks free and runs
        ClearSight();
        var starly = game.StandWild("Starly", 4, 46, 57, Direction.Down);
        Frames(20);
        SeedFor(starly.Pokemon, "Poké Ball", 3, false, false, r => r.End == FieldThrowEnd.BrokeFree && r.Escape == FieldEscape.Flees && r.Shakes >= 1);
        ThrowAndWatch(null, null, "l83_field_catch_flees");
        Frames(10);
        Shot("l83b_field_catch_fled");

        // ---- An alpha in the tall grass
        ClearSight();
        At("ObsidianFieldlands", 30, 24, Direction.Up);
        game.LocationSign.Hide();
        game.StandWild("Ponyta", 15, 30, 21, Direction.Left, alpha: true);
        Frames(40);
        Shot("wh16_alpha_ponyta");

        // ---- A Gigaton Ball thrown five tiles: short of its mark
        ClearSight();
        At("ObsidianFieldlands", 46, 62, Direction.Up);
        game.Bag.AddItem(ItemDatabase.Get("Gigaton Ball")!, 3);
        var far = game.StandWild("Geodude", 5, 46, 57, Direction.Up);
        Frames(20);
        // The ball in hand is the last thrown: the Gigaton Ball is thrown once a Poké Ball has been, so put it in hand by throwing it from near first
        ThrowWith("Gigaton Ball");
        ThrowAndWatch(null, null, "wh17_gigaton_short");

        // ---- Three caught: the trial passed at the camp
        story.SetVar("VAR_HISUI_TRIAL_TO", (int)game.Statistics.Get(Statistics.FieldCatches));
        ClearSight();
        At("ObsidianFieldlands", 45, 83, Direction.Up);
        Frames(10);
        game.Interact();
        ReadOn("wh18_trial_passed", 1);
        Console.WriteLine($"trial: VAR_HISUI_STORY {story.Var("VAR_HISUI_STORY")}, Survey Corps {story.Has("FLAG_HISUI_SURVEY_CORPS")}, Feather Balls {game.Bag.GetQuantity(ItemDatabase.Get("Feather Ball")!)}");

        // ---- The camp's warden takes the player back to the gate
        At("ObsidianFieldlands", 47, 89, Direction.Left);
        Frames(10);
        game.Interact();
        Frames(4);
        ReadOn();
        for (int i = 0; i < 240 && game.Map.AreaAt(game.Player.GridX, game.Player.GridY)?.Key != "jubilife_village"; i++) Frames(1);
        Frames(20);
        Console.WriteLine($"warden: now on {game.Map.Name} at {game.Player.GridX},{game.Player.GridY} in {game.Map.AreaAt(game.Player.GridX, game.Player.GridY)?.Key}");
        Shot("wh19_back_at_the_gate");

        void ThrowWith(string ball) => game.LastFieldBallName = ball;
    }
}
