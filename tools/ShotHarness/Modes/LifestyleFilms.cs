using System;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Ai;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // ---------------------------------------------------------------- the film desk (plan 43 · LF10)

    // LIFESTYLE_PART=films alone (not part of the whole mode): a battle recorded here and kept in folders of its own under
    // the out dir, the desk's list (lfa0), its cutting page with three cuts, a title, a song and a caption (lfa1), the
    // title's keyboard (lfa1b), the film's title card (lfa2), a cut under its caption (lfa3), the card between two cuts
    // (lfa3b), the end card (lfa3c) and the Vs. Recorder's FILMS tab (lfa4). Through the desk's own buttons.
    private void LifestyleFilms()
    {
        string replays = Path.Combine(outDir, "films_replays"), films = Path.Combine(outDir, "films_films");
        foreach (string folder in new[] { replays, films })
            if (Directory.Exists(folder)) Directory.Delete(folder, recursive: true);
        string replaysWas = game.ReplaysFolder, filmsWas = game.FilmsFolder;
        game.ReplaysFolder = replays;
        game.FilmsFolder = films;

        // A battle of its own, on a seed of its own, nothing drawn from the game's chance
        var mine = new Party();
        mine.Add(new Pokemon(PokemonDatabase.Get("Monferno")!, 22));
        mine.Add(new Pokemon(PokemonDatabase.Get("Staravia")!, 21));
        foreach (var (species, level) in new[] { ("Luxio", 21), ("Roselia", 20), ("Ponyta", 20), ("Buizel", 20) })
            mine.Add(new Pokemon(PokemonDatabase.Get(species)!, level));
        var foe = new Trainer { Id = "harness_film", Name = "Tristan", TrainerClass = "Youngster", PrizeMoney = 64, Ai = AiFlags.Basic };
        foe.Party.Add(new Pokemon(PokemonDatabase.Get("Shinx")!, 17));
        foe.Party.Add(new Pokemon(PokemonDatabase.Get("Budew")!, 18));
        foreach (var (species, level) in new[] { ("Starly", 15), ("Bidoof", 16), ("Zubat", 16), ("Geodude", 15) })
            foe.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, level));
        var fought = new BattleEngine(new BattleSetup
        {
            PlayerParty = mine, Inventory = new Inventory(), Pokedex = new Pokedex(), Trainers = { foe },
            Random = new BattleRandom(20261128), PlayerName = PlayerIdentity.Name
        });
        for (int guard = 0; guard < 200000 && !fought.IsBattleOver; guard++)
        {
            fought.Update(1f / 30f);
            if (fought.IsWaitingForConfirm || fought.HUD.MenuState == BattleMenuState.LearnMove) fought.ConfirmMessage();
            else if (fought.IsChoosingReplacement) fought.SelectSwitch(Enumerable.Range(0, mine.Count).First(i => !mine.Members[i].IsFainted));
            // The first move that hurts, so a longer battle comes to its end
            else if (fought.HUD.MenuState == BattleMenuState.Main)
                fought.SelectMove(Math.Max(0, fought.PlayerPokemon.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status && m.CurrentPP > 0)));
        }
        Console.WriteLine($"films: the harness's battle is over: {fought.IsBattleOver}");
        if (fought.RecordFile(GameClock.Today) is not { } file)
        {
            Console.WriteLine("!! no recording of the harness's battle");
            return;
        }
        file.WriteTo(replays);

        game.State = GameState.Overworld;
        game.OpenFilmDesk();
        Frames(30);
        Shot("lfa0_film_desk");

        var desk = game.FilmDesk;
        desk.Confirm();
        Frames(10);
        var turns = desk.Offered.Select(h => h.Turn).ToList();
        Console.WriteLine($"films: {turns.Count} turns offered: {string.Join(" ", desk.Offered.Select(h => $"{h.Turn + 1}:{h.Moments}"))}");
        // Three cuts: the first, the middle and the last turn offered
        foreach (int turn in new[] { turns[0], turns[turns.Count / 2], turns[^1] }.Distinct())
        {
            desk.PointAt(turns.IndexOf(turn) + 2);
            desk.Confirm();
        }
        desk.PointAt(1);
        for (int i = 0; i < desk.Songs.Count && desk.Song == null; i++) desk.Change(1);
        desk.PointAt(0);
        desk.Confirm();
        for (int i = 0; i < 12; i++) { desk.Move(i % 3 - 1, i % 4 == 0 ? 1 : 0); desk.Confirm(); }
        Frames(20);
        Shot("lfa1b_film_title_keyboard");
        desk.ToDone();
        desk.Confirm();
        desk.PointAt(turns.IndexOf(turns[0]) + 2);
        desk.SetCaption(null);
        desk.Change(1);
        desk.TakeRequest();
        desk.SetCaption(new[] { "feelings:happy", "small:together" });
        Frames(20);
        Shot("lfa1_film_cuts");

        // Six cuts at once, the most a film holds, and the three more taken back again (lfa1c)
        var more = turns.Where(t => !desk.IsCut(t)).Take(6 - desk.CutCount).ToList();
        foreach (int turn in more) { desk.PointAt(turns.IndexOf(turn) + 2); desk.Confirm(); desk.TakeRequest(); }
        desk.PointAt(turns.IndexOf(turns[^1]) + 2);
        Frames(20);
        Console.WriteLine($"films: {desk.CutCount} cuts for the sixth shot");
        Shot("lfa1c_film_six_cuts");
        foreach (int turn in more) { desk.PointAt(turns.IndexOf(turn) + 2); desk.Confirm(); desk.TakeRequest(); }

        var film = desk.Build()!;
        Console.WriteLine($"films: \"{film.Title}\", {film.Cuts.Count} cuts of turns {string.Join(", ", film.Cuts.Select(c => c.Turn + 1))}, song {film.Song ?? "(the battle's own)"}");
        film.WriteTo(films);
        desk.Cancel();
        desk.Cancel();
        Frames(10);

        // Watched from the Vs. Recorder's FILMS tab
        game.State = GameState.Overworld;
        game.Bag.AddItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
        game.UseFieldItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
        Frames(30);
        game.ReplayList.ChangeTab();
        Frames(10);
        Shot("lfa4_films_tab");
        game.ReplayList.Confirm();
        for (int i = 0; i < 600 && !(game.State == GameState.Battle && game.Battle?.Reel != null); i++) Frames(1);
        if (game.Battle?.Reel is not { } reel)
        {
            Console.WriteLine($"!! the film never began; the game is in {game.State}");
        }
        else
        {
            Frames(30);
            Shot("lfa2_film_title_card");
            bool cut = false, between = false, ending = false;
            for (int i = 0; i < 60 * 600 && game.State == GameState.Battle; i++)
            {
                Frames(1);
                if (!cut && reel.Phase == FilmPhase.Cut && reel.Caption.Length > 0) { Frames(40); Shot("lfa3_film_caption"); cut = true; }
                if (!between && reel.Phase == FilmPhase.Between && reel.CardAge > 0.3f) { Shot("lfa3b_film_between"); between = true; }
                if (!ending && reel.Phase == FilmPhase.End && reel.CardAge > 0.3f) { Shot("lfa3c_film_end"); ending = true; }
            }
            Console.WriteLine($"films: shown turns {string.Join(", ", reel.Shown.Select(t => t + 1))}; done {reel.Done}; the game is in {game.State}");
            for (int i = 0; i < 600 && game.State != GameState.ReplayList; i++) Frames(1);
            game.ReplayList.Cancel();
            Frames(10);
        }
        game.State = GameState.Overworld;
        game.ReplaysFolder = replaysWas;
        game.FilmsFolder = filmsWas;
    }
}
