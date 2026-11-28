using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    // ---------------------------------------------------------------- the cafés and the travelling folk (plan 43 · LF9)

    // LIFESTYLE_PART=cafes alone (not part of the whole mode): the Cafe Cabin's counter and menu (lf90), the player
    // sitting with the drink (lf91) and the card after its first stamp (lf92), the tenth stamp's card at Cafe Lumiere
    // (lf92b), then each of the week's folk where the week seats them: the singer (lf93) and the song made of two words
    // (lf94), the storyteller's tale (lf95), the swapper (lf96) and the word-collector's lesson (lf97), and the picker
    // with the words taught (lf97b). Every cafe's room with its folk is shot too (lf98_<cafe>). Through the scripts.
    private void LifestyleCafes()
    {
        game.Money = 20000;
        game.Party.Clear();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Buneary")!, 20));
        game.CafeCards.Clear();
        // A decoration of the player's own for the swapper to take
        game.Decorations.Add(new StoredDecoration { Kind = 1 });

        int week = TravellingFolk.Week(GameClock.Today);
        var seats = TravellingFolk.Seating(week);
        var cafes = CafeDatabase.All;
        Console.WriteLine($"cafes: week {week}: {string.Join(", ", cafes.Select((c, i) => $"{c.Id}={seats[i]?.ToString() ?? "nobody"}"))}");

        // Everyone of the game who runs a script in a cafe, on whichever map has the room
        (Map Map, NPC Who)? Person(Cafe cafe, string script)
        {
            foreach (string name in MapDatabase.MapNames)
            {
                var map = MapDatabase.Get(name);
                bool room = string.Equals(map.Name, cafe.Place, StringComparison.OrdinalIgnoreCase);
                var found = map.Everyone.FirstOrDefault(n => n.Script == script && (room || string.Equals(map.AreaAt(n.GridX, n.GridY)?.Key, cafe.Place, StringComparison.OrdinalIgnoreCase)));
                if (found != null) return (map, found);
            }
            return null;
        }

        // Stands the player where the person can be spoken to, facing them (across a counter too), come into the place
        bool Visit(Cafe cafe, string script, bool fromTheSide = false)
        {
            if (Person(cafe, script) is not { } p) { Console.WriteLine($"!! no {script} at {cafe.Id}"); return false; }
            var (map, who) = p;
            // (from a side where whoever sits would be hidden behind the player standing south of them)
            var from = new[] { (0, 1, Direction.Up), (-1, 0, Direction.Right), (1, 0, Direction.Left), (0, 2, Direction.Up), (0, -1, Direction.Down), (-2, 0, Direction.Right), (2, 0, Direction.Left) };
            if (fromTheSide) from = from.OrderBy(t => t.Item1 == 0 ? 1 : 0).ToArray();
            foreach (var (dx, dy, facing) in from)
            {
                int x = who.GridX + dx, y = who.GridY + dy;
                if (!map.IsWalkable(x, y)) continue;
                At(map.Name, x, y, facing);
                game.ArriveOnMap();
                Frames(30);
                game.LocationSign.Hide();
                Frames(10);
                game.Player.SetPosition(x, y, facing);
                game.Interact();
                Frames(10);
                if (engine.ScriptRunning || game.Dialogue.IsActive) return true;
            }
            Console.WriteLine($"!! {script} at {cafe.Id} could not be spoken to at {who.GridX},{who.GridY}");
            return false;
        }

        // Reads the script on until a line (or question) holds a word, or until a state comes up; each question takes the
        // next of the answers given (the first once they run out). Stops on the line, written whole
        bool Until(Func<bool> stop, Queue<int>? answers = null)
        {
            for (int i = 0; i < 3000; i++)
            {
                if (game.Dialogue.IsActive) { game.Dialogue.FinishLine(); Frames(2); }
                if (stop()) { Frames(20); return true; }
                if (engine.Choice.IsOpen)
                {
                    int answer = answers != null && answers.Count > 0 ? answers.Dequeue() : 0;
                    for (int k = 0; k < answer; k++) engine.Choice.Move(1);
                    engine.Choice.Confirm(); Frames(4);
                    continue;
                }
                if (game.Dialogue.IsActive) { game.Dialogue.Advance(); Frames(2); continue; }
                if (!engine.ScriptRunning && game.State == GameState.Overworld) return false;
                Frames(2);
            }
            return false;
        }

        bool Says(string word) => game.Dialogue.IsActive && game.Dialogue.VisibleText.Contains(word, StringComparison.OrdinalIgnoreCase);

        void Finish()
        {
            Until(() => false);
            for (int i = 0; i < 20 && game.State != GameState.Overworld; i++)
            {
                if (game.State == GameState.CafeCard) { game.CafeCardScreen.Close(); Frames(4); }
                else if (game.State == GameState.Phrases) { game.Phrases.Cancel(); Frames(4); }
                else Frames(4);
                Until(() => false);
            }
            Frames(10);
            Console.WriteLine($"  after: state {game.State}, money {game.Money}");
        }

        // The Cafe Cabin: its menu, a drink sat with and the card
        var cabin = cafes.First(c => c.Id == "cabin");
        if (Visit(cabin, "Barista"))
        {
            if (Until(() => engine.Choice.IsOpen)) Shot("lf90_cafe_menu");
            else Console.WriteLine("!! the menu never came");
            engine.Choice.Confirm(); Frames(4);
            if (Until(() => game.Player.GridX == 1 && game.Player.GridY == 6 && game.Dialogue.IsActive)) Shot("lf91_cafe_seated");
            else Console.WriteLine("!! the player never sat");
            if (Until(() => game.State == GameState.CafeCard)) { Frames(30); Shot("lf92_cafe_card"); game.CafeCardScreen.Close(); Frames(4); }
            else Console.WriteLine("!! the card never showed");
            Finish();
        }
        Console.WriteLine($"cafes: cabin stamps {game.CafeCards.StampsAt("cabin")}");

        // The tenth stamp at Cafe Lumiere, the card full and the gift given
        var lumiere = cafes.First(c => c.Id == "lumiose");
        for (int day = 1; day <= 9; day++) game.CafeCards.Drink("lumiose", day);
        if (Visit(lumiere, "Barista"))
        {
            if (Until(() => game.State == GameState.CafeCard)) { Frames(30); Shot("lf92b_cafe_card_full"); game.CafeCardScreen.Close(); Frames(4); }
            else Console.WriteLine("!! no full card");
            Finish();
        }

        // Every cafe, with whoever of the folk sits there this week
        for (int i = 0; i < cafes.Count; i++)
        {
            var cafe = cafes[i];
            if (Person(cafe, "Barista") is not { } p) continue;
            var (map, barista) = p;
            var seat = Person(cafe, "FolkSinger");
            if (seat is not { } s) continue;
            var sx = s.Who.GridX;
            var sy = s.Who.GridY;
            var spot = new[] { (sx, sy + 2), (sx - 2, sy), (sx + 2, sy), (sx, sy + 1), (sx - 1, sy), (sx + 1, sy), (sx - 2, sy + 1), (sx + 2, sy + 1) }
                .FirstOrDefault(t => s.Map.IsWalkable(t.Item1, t.Item2));
            At(s.Map.Name, spot.Item1, spot.Item2, Direction.Up);
            game.ArriveOnMap();
            Frames(60);
            game.LocationSign.Hide();
            Frames(10);
            var sitting = s.Map.NPCs.Where(n => n.Script?.StartsWith("Folk") == true).Select(n => $"{n.Script}@{n.GridX},{n.GridY} as {n.NpcType}").ToList();
            Console.WriteLine($"lf98_{cafe.Id}: {map.Name}, barista at {barista.GridX},{barista.GridY}, sitting {string.Join("; ", sitting)}; expected {seats[i]?.ToString() ?? "nobody"}");
            Shot($"lf98_{cafe.Id}");
        }

        Cafe? Seat(Folk folk)
        {
            for (int i = 0; i < cafes.Count; i++) if (seats[i] == folk) return cafes[i];
            Console.WriteLine($"!! nobody seats the {folk} this week");
            return null;
        }

        // The singer: spoken to, then two words picked and the song made of them
        if (Seat(Folk.Singer) is { } singers && Visit(singers, "FolkSinger"))
        {
            if (Until(() => engine.Choice.IsOpen)) Shot("lf93_folk_singer");
            engine.Choice.Confirm(); Frames(4);
            if (Until(() => game.State == GameState.Phrases))
            {
                var picker = game.Phrases;
                Frames(15);
                picker.Entry!.Choose(0, "feelings:happy");
                picker.Entry!.Choose(1, "small:together");
                Frames(4);
                picker.ToDone(); picker.Confirm(); Frames(30);
                Console.WriteLine($"  the words: {string.Join(" ", game.Story.PhraseOf(TravellingFolk.SongPhrase) ?? Array.Empty<string>())}");
                // The song's own lines come after the tune starts: the first that holds one of the words, or the second line
                int lines = 0;
                string last = "";
                if (Until(() =>
                {
                    if (!game.Dialogue.IsActive) return false;
                    if (game.Dialogue.VisibleText != last) { last = game.Dialogue.VisibleText; lines++; }
                    return lines >= 2;
                })) Shot("lf94_folk_song");
                Console.WriteLine($"  the song's line: {last}");
            }
            else Console.WriteLine("!! the picker never came");
            Finish();
        }

        if (Seat(Folk.Storyteller) is { } tellers && Visit(tellers, "FolkStoryteller", fromTheSide: true))
        {
            int lines = 0;
            string last = "";
            if (Until(() =>
            {
                if (!game.Dialogue.IsActive) return false;
                if (game.Dialogue.VisibleText != last) { last = game.Dialogue.VisibleText; lines++; }
                return lines >= 2;
            })) Shot("lf95_folk_storyteller");
            Console.WriteLine($"  the tale's line: {last}");
            Finish();
        }

        if (Seat(Folk.Swapper) is { } swappers && Visit(swappers, "FolkSwapper"))
        {
            if (Until(() => engine.Choice.IsOpen)) Shot("lf96_folk_swapper");
            Finish();
        }

        if (Seat(Folk.Collector) is { } collectors && Visit(collectors, "FolkCollector"))
        {
            int lines = 0;
            string last = "";
            if (Until(() =>
            {
                if (!game.Dialogue.IsActive) return false;
                if (game.Dialogue.VisibleText != last) { last = game.Dialogue.VisibleText; lines++; }
                return lines >= 2;
            })) Shot("lf97_folk_words");
            Console.WriteLine($"  the lesson's line: {last}; taught {game.Story.Var(TravellingFolk.TaughtVar)}");
            Finish();
        }

        // The words taught in the picker, in the Roadside Sayings' group
        game.Phrases.Open("HARNESS", new PhraseGroups(Enumerable.Empty<string>(), Enumerable.Empty<string>(), TravellingFolk.Taught(game.Story.Var(TravellingFolk.TaughtVar))), null);
        Console.WriteLine($"cafes: the Roadside words taught: {string.Join(", ", TravellingFolk.Taught(game.Story.Var(TravellingFolk.TaughtVar)))}");
        game.State = GameState.Phrases;
        game.Phrases.Confirm();
        for (int i = 0; i < 4; i++) game.Phrases.Move(0, 1);
        Frames(20);
        Shot("lf97b_roadside_group");
        game.Phrases.Confirm();
        Frames(20);
        Shot("lf97c_roadside_words");
        game.Phrases.Cancel(); game.Phrases.Cancel(); game.Phrases.Cancel();
        game.State = GameState.Overworld;
        Frames(10);
    }
}
