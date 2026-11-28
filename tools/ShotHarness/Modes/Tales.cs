using System;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    // ---------------------------------------------------------------- the Tales (plan 46 · CP11)

    // The Tales (tl*; not part of "all"): the Book of Tales in the bag and three tales learned by their flags, a wild
    // battle's move menu with the TALE button offered (tl01) and armed (tl02), the tale told and its sky over the stage
    // (tl03, its line; tl04, the next menu under it), and the Book's pages (tl05, tl06). It prints the tale armed, the
    // rules' tale and the screen's.
    public void TalesMode()
    {
        game.State = GameState.Overworld;
        game.LocationSign.Hide();
        game.Bag.AddItem(ItemDatabase.Get(TaleTable.BookItem)!, 1);
        foreach (var id in new[] { "zmeu", "varcolac", "ielele" }) game.Story.Set(TaleTable.FlagOf(id));

        At("Sinnoh", 116, 886, Direction.Right);
        game.LocationSign.Hide();
        game.Party.Clear();
        var lead = new Pokemon(PokemonDatabase.Get("Monferno")!, 40);
        game.Party.Add(lead);
        game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Bidoof", MinLevel = 30, MaxLevel = 30, Weight = 100 });
        for (int i = 0; i < 600 && game.State != GameState.Battle; i++) Frames(1);
        var battle = game.Battle!;
        ToMainMenu(battle);
        battle.SelectMainMenuOption(0);
        Frames(20);
        Console.WriteLine($"tales: can tell {battle.CanTellTaleNow}, offered {battle.TaleOffered}");
        Shot("tl01_battle_tale_offered");
        battle.ToggleTale();
        Frames(10);
        Shot("tl02_battle_tale_armed");
        Console.WriteLine($"tales: armed {battle.TaleArmed}");
        int hit = lead.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status);
        battle.SelectMove(Math.Max(0, hit));
        for (int i = 0; i < 400 && !battle.CurrentMessage.Contains("tale of"); i++) Frames(1);
        Skip(0.8);
        Shot("tl03_tale_told");
        ToMainMenu(battle);
        Frames(20);
        Shot("tl04_menu_under_the_tale");
        Console.WriteLine($"tales: rules {battle.Core.Field.Tale?.Id} {battle.Core.Field.Tale?.Turns}, screen {battle.Anim.Tale}");

        // ---- the Book, after the battle is left behind
        game.State = GameState.Overworld;
        game.OpenBookOfTales();
        Frames(30);
        Shot("tl05_book_first_page");
        game.BookOfTalesScreen.Turn(1);
        Frames(10);
        Shot("tl06_book_second_page");
        Console.WriteLine($"book: {game.BookOfTalesScreen.Tales.Count} tales, page {game.BookOfTalesScreen.Page} {game.BookOfTalesScreen.Current}");
        game.BookOfTalesScreen.Close();
        Frames(2);

        TalesLooks();
    }

    // ---------------------------------------------------------------- the Tales' looks and a waking (plan 46 · CP12)

    // After CP11's shots, so they stand where they did: each tale's look on the sky and over the field at a battle's
    // menu (tl10_look_<tale>, the screen's own tale set as a menu settles it), two after dark (tl11_night_*), a
    // Solzmeu waking to the Zmeu's tale at four moments of its cue with its platform close up (tl20 to tl23), and the
    // Book with every tale learned and who wakes to each (tl30, tl31). It prints the tale on screen, the quads drawn
    // and whether the Tale Form's model was made ready before the tale was told.
    private void TalesLooks()
    {
        var all = TaleTable.Default.All.Select(t => t.Id).ToList();
        foreach (var id in all) game.Story.Set(TaleTable.FlagOf(id));

        game.State = GameState.Overworld;
        At("Sinnoh", 116, 886, Direction.Right);
        game.LocationSign.Hide();
        game.Party.Clear();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Monferno")!, 40));
        game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Bidoof", MinLevel = 30, MaxLevel = 30, Weight = 100 });
        for (int i = 0; i < 600 && game.State != GameState.Battle; i++) Frames(1);
        var battle = game.Battle!;
        ToMainMenu(battle);
        foreach (var id in all)
        {
            battle.Anim.SettleTale(id);
            Skip(0.4);
            Shot($"tl10_look_{id}");
            Console.WriteLine($"tale look {id}: screen {battle.Anim.Tale}, strength {battle.Anim.TaleStrength:0.00}");
        }
        var hour = GameClock.Fixed;
        GameClock.Fixed = TimeOfDay.Night;
        foreach (var id in new[] { "varcolac", "ielele" })
        {
            battle.Anim.SettleTale(id);
            Skip(0.4);
            Shot($"tl11_night_{id}");
        }
        GameClock.Fixed = hour;
        battle.Anim.SettleTale(null);
        game.State = GameState.Overworld;

        // ---- A Solzmeu wakes to the Zmeu's tale
        game.Party.Clear();
        var solzmeu = new Pokemon(PokemonDatabase.Get("Solzmeu")!, 60);
        game.Party.Add(solzmeu);
        string form = TaleTable.Default.Get("zmeu")!.FormFor("Solzmeu")!;
        game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Bidoof", MinLevel = 40, MaxLevel = 40, Weight = 100 });
        for (int i = 0; i < 600 && game.State != GameState.Battle; i++) Frames(1);
        battle = game.Battle!;
        ToMainMenu(battle);
        Console.WriteLine($"tale form {form}: model ready before the telling {PokemonModels.TryGet(PokemonLook.Of(form, solzmeu.Gender == Gender.Female, solzmeu.IsShiny), out _)}");
        battle.SelectMainMenuOption(0);
        Frames(10);
        while (battle.TaleOffered is { } offered && offered != "zmeu" && battle.ToggleTale()) Frames(1);
        if (battle.TaleArmed == null) battle.ToggleTale();
        Console.WriteLine($"tales: armed {battle.TaleArmed}");
        int hit = solzmeu.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status);
        battle.SelectMove(Math.Max(0, hit));
        for (int i = 0; i < 900 && !battle.CurrentMessage.Contains("woke to the tale"); i++)
        {
            if (battle.HUD.MenuState == BattleMenuState.Message && !battle.CurrentMessage.Contains("woke") && battle.Anim.Cues.Count == 0 && i % 30 == 29) battle.ConfirmMessage();
            Frames(1);
        }
        Console.WriteLine($"wake line: '{battle.CurrentMessage}'");
        var ages = new[] { (0.3, "a_telling"), (0.4, "b_light"), (0.25, "c_woken"), (0.4, "d_settling") };
        int n = 0;
        foreach (var (wait, name) in ages)
        {
            Skip(wait);
            var cue = battle.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Tale);
            Shot($"tl2{n}_wake_{name}");
            ShotCrop($"tl2{n}_wake_{name}_close", 60, 190, 760, 600, 2);
            Console.WriteLine($"wake {name}: cue age {cue?.Age:0.00}, shown form {battle.PlayerPokemon?.Form}");
            n++;
        }
        game.State = GameState.Overworld;

        // ---- The Book with every tale and who wakes to each
        game.Pokedex.RegisterSeen(PokemonDatabase.Get("Solzmeu")!.DexNumber);
        game.OpenBookOfTales();
        Frames(30);
        Shot("tl30_book_wakers");
        game.BookOfTalesScreen.Turn(1);
        Frames(10);
        Shot("tl31_book_second");
        Console.WriteLine($"book: {game.BookOfTalesScreen.Tales.Count} tales; wakers {string.Join(", ", game.BookOfTalesScreen.WakersNow.Select(w => w ?? "?"))}");
        game.BookOfTalesScreen.Close();
        Frames(2);
    }
}
