using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;

partial class Harness
{
    // ---------------------------------------------------------------- the cards of the people beaten (plan 43 · LF2)

    // LIFESTYLE_PART=cards alone (not part of the whole mode): Roark beaten in his Gym in a battle of the field and the
    // Trainer Card turned to the cards' page with his card on it (lf22) and opened large (lf21); then a full album of
    // twelve, made by the album's own Give from real teams of the data, the ones with six Pokemon and the longest names
    // among them: its two sheets (lf20, lf20b), a card of six opened (lf23) and the longest name's (lf24).
    private void LifestyleCards()
    {
        At("Sinnoh", 116, 887, Direction.Down);
        game.LocationSign.Hide();
        var lead = new Pokemon(PokemonDatabase.Get("Kyogre")!, 100);
        lead.Moves.Clear();
        lead.Moves.Add(MoveDatabase.Create("Surf"));
        game.Party.Clear();
        game.Party.Add(lead);
        game.CardAlbum.Load(null);

        // Waits for the sheet's busts (they are never waited for by the game itself)
        void BustsIn()
        {
            // (rigs are meshed on the computer's own time, so the wait is by its clock, not by frames)
            var waited = System.Diagnostics.Stopwatch.StartNew();
            while (waited.Elapsed.TotalSeconds < 45 && (game.AlbumBustsInView.Count == 0 || game.AlbumBustsRendered < game.AlbumBustsInView.Count))
            {
                Frames(1);
                System.Threading.Thread.Sleep(5);
            }
            Frames(90);
            Console.WriteLine($"  busts: {game.AlbumBustsRendered} of {game.AlbumBustsInView.Count} rendered ({string.Join(", ", game.AlbumBustsInView.Select(b => b.Look + (b.Large ? " large" : "")))})");
        }

        void ToTheCards()
        {
            game.OpenTrainerCard();
            Frames(40);
            if (!game.TrainerCard.GoTo(CardPage.Cards)) Console.WriteLine("!! the Trainer Card has no cards' page");
            Frames(40);
        }

        void Close()
        {
            game.TrainerCard.PressCancel();
            if (game.TrainerCard.IsActive) game.TrainerCard.PressCancel();
            Frames(30);
            game.State = GameState.Overworld;
            Frames(10);
        }

        // Roark, as his Gym has him: spoken to, his script's battle won, the rest of the script read on
        var gym = MapDatabase.Get("OreburghGym");
        var roark = gym.Everyone.FirstOrDefault(n => n.Script == "Roark");
        if (roark == null) { Console.WriteLine($"!! no Roark on {gym.Name}"); return; }
        At(gym.Name, roark.GridX, roark.GridY + 1, Direction.Up);
        game.LocationSign.Hide();
        Frames(20);
        game.Interact();
        BattleEngine? won = null;
        for (int i = 0; i < 6000 && (engine.ScriptRunning || game.Dialogue.IsActive || game.State != GameState.Overworld); i++)
        {
            if (game.State == GameState.Battle && game.Battle is { } battle)
            {
                won = battle;
                if (battle.HUD.MenuState == BattleMenuState.Main)
                {
                    battle.EnemyPokemon.CurrentHP = 1;
                    battle.SelectMove(0);
                }
                else Confirm(battle);
                Skip(0.4);
                continue;
            }
            if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); continue; }
            if (game.Dialogue.IsActive) { game.Dialogue.FinishLine(); Frames(2); game.Dialogue.Advance(); Frames(2); continue; }
            Frames(2);
        }
        Console.WriteLine($"cards: Roark's battle {won?.Result}");
        Console.WriteLine($"cards: {game.CardAlbum.Cards.Count} card(s) after it: {string.Join(", ", game.CardAlbum.Cards.Select(c => $"{c.Id} '{c.Name}' as {c.Look}"))}");
        At("Sinnoh", 116, 887, Direction.Down);
        game.LocationSign.Hide();
        Frames(10);
        ToTheCards();
        BustsIn();
        Shot("lf22_card_new_after_battle");
        game.TrainerCard.PressConfirm();
        BustsIn();
        Shot("lf21_card_roark");
        game.TrainerCard.PressCancel();
        Close();

        // A full album: Roark's, then teams of the data from across the regions, the fullest and longest-named first
        var every = TrainerDatabase.All.Concat(TrainerDatabase.Regions.SelectMany(r => TrainerDatabase.OfRegion(r)))
            .Concat(TrainerDatabase.Ours)
            .Where(t => CardAlbum.PersonOf(t.Id) != null)
            .GroupBy(t => CardAlbum.PersonOf(t.Id)!.Value).Select(g => g.First()).ToList();
        string Named(string id) => CardAlbum.PersonOf(id)!.Value.Name;
        var chosen = new List<Trainer>();
        void Take(Func<TrainerRecord, bool> which, int count)
        {
            foreach (var record in every.Where(which).Where(r => chosen.All(c => !string.Equals(c.Id, r.Id, StringComparison.OrdinalIgnoreCase))).Take(count).ToList())
            {
                var trainer = new Trainer { Id = record.Id };
                TrainerDatabase.Fill(trainer, TrainerDatabase.Get(record.Id)!);
                // A map's person gives the battle their look; a card made up here takes the look of their name, if any
                string looked = new[] { record.Name, record.Name.ToLowerInvariant(), record.Name.Replace(" ", "").Replace(".", "") }
                    .FirstOrDefault(CharacterStyles.Default.Has) ?? "";
                if (looked.Length > 0) trainer.Look = looked;
                chosen.Add(trainer);
            }
        }
        // (two with the longest names the data has, then six-strong teams, then one of each of a few regions)
        Take(r => r.Class.StartsWith("Elite Four ") || r.Class.StartsWith("Leader "), 0);
        // (first whoever has the longest first line in battle, among every card the data can make: the plate's rows)
        var wordiest = every.OrderByDescending(r => TrainerLines.SetOf(r.Id)?.Lines.FirstOrDefault()?.Text.Length ?? 0)
            .ThenBy(r => r.Id, StringComparer.Ordinal).First();
        Console.WriteLine($"cards: the longest first line is {wordiest.Id}'s, {TrainerLines.SetOf(wordiest.Id)?.Lines.FirstOrDefault()?.Text.Length ?? 0} letters");
        Take(x => x.Id == wordiest.Id, 1);
        foreach (var r in every.OrderByDescending(r => r.Name.Length).ThenBy(r => r.Id, StringComparer.Ordinal).Take(2)) Take(x => x.Id == r.Id, 1);
        foreach (var r in every.Where(r => r.Party.Count >= 6).OrderByDescending(r => r.Name.Length).ThenBy(r => r.Id, StringComparer.Ordinal).Take(3)) Take(x => x.Id == r.Id, 1);
        Take(r => r.Class is "Champion" or "Champion " || r.Class.Contains("Champion"), 2);
        Take(r => CardAlbum.RegionOf(r.Id) == RegionDatabase.Kanto, 1);
        Take(r => CardAlbum.RegionOf(r.Id) == RegionDatabase.Johto, 1);
        Take(r => CardAlbum.RegionOf(r.Id) == RegionDatabase.Hoenn, 1);
        Take(r => CardAlbum.RegionOf(r.Id) == RegionDatabase.Unova, 2);
        Take(r => CardAlbum.RegionOf(r.Id) == "Kalos", 1);
        Take(r => CardAlbum.RegionOf(r.Id) == "Paldea", 1);
        Take(r => true, 20);
        foreach (var trainer in chosen)
        {
            if (game.CardAlbum.Cards.Count >= 12) break;
            game.CardAlbum.Give(trainer.Id, PlayerIdentity.Fill(trainer.Name), CharacterStyles.Default.InBattle(trainer));
        }
        var shown = game.CardAlbum.Shown();
        Console.WriteLine($"cards: {shown.Count} in the album");
        ToTheCards();
        var entries = game.AlbumShown;
        foreach (var model in entries.SelectMany(e => e.Team).Select(m => m.Model).Distinct()) PokemonSprites.Request(model);
        PokemonSprites.Flush(game.RenderContext);
        for (int i = 0; i < entries.Count; i++)
            Console.WriteLine($"  {i}: {entries[i].Name} ({entries[i].Rank}, {entries[i].Region}) team {entries[i].Team.Count}, line '{entries[i].Line}'");
        BustsIn();
        Shot("lf20_cards_page");
        for (int i = 0; i < TrainerCardScreen.CardsPerSheet; i++) game.TrainerCard.MoveCard(1, 0);
        BustsIn();
        Shot("lf20b_cards_second_sheet");
        void Open(int at, string name)
        {
            while (game.TrainerCard.CardCursor > at) game.TrainerCard.MoveCard(-1, 0);
            while (game.TrainerCard.CardCursor < at && game.TrainerCard.MoveCard(1, 0)) { }
            game.TrainerCard.PressConfirm();
            BustsIn();
            Shot(name);
            game.TrainerCard.PressCancel();
            Frames(10);
        }
        var six = Enumerable.Range(0, entries.Count).Where(i => entries[i].Team.Count >= 6)
            .OrderByDescending(i => entries[i].Line.Length).FirstOrDefault(-1);
        if (six >= 0) Open(six, "lf23_card_team_of_six");
        else Console.WriteLine("!! no card with a team of six");
        Open(Enumerable.Range(0, entries.Count).OrderByDescending(i => entries[i].Name.Length).First(), "lf24_card_longest_name");
        Open(Enumerable.Range(0, entries.Count).OrderByDescending(i => entries[i].Line.Length).First(), "lf25_card_longest_line");
        Close();
    }
}
