using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.LinkRooms;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// The link rooms' games (plan 42 · PS9; not part of <c>all</c>; <c>lr*</c>): a new game in Kanto with a Pikachu, Two
    /// Island's Joyful Game Corner with its board unwritten (<c>lr01_joyful_board</c>), the man's offer and the skipping
    /// game's briefing (<c>lr02_rope_briefing</c>), the rope turning (<c>lr03_rope</c>), a turn all four jumped in time
    /// (<c>lr04_all_together</c>), the run played on by the autopilot until the player's jump is left out
    /// (<c>lr05_miss</c>), the results and the prize (<c>lr06_rope_results</c>, <c>lr07_prize</c>) and the board written up
    /// (<c>lr08_board_written</c>); then a new game in Hoenn, Mossdeep's guide, the berry race's briefing
    /// (<c>lr09_berries_briefing</c>), the berries falling (<c>lr10_berries</c>), a rotten one caught
    /// (<c>lr11_rotten</c>), the results (<c>lr12_berry_results</c>) and the board there (<c>lr13_mossdeep_board</c>). It
    /// prints each game's turns and scores, the prize and what the bag holds.
    /// </summary>
    public void LinkRoomsMode()
    {
        var screen = game.RideScreen;
        DialogueManager Box() => game.Dialogue;

        void Begin(string region)
        {
            engine.NewGameRegion = region;
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.SaveSlot = 1;
            game.LocationSign.Hide();
            game.Party.Add(new Pokemon(PokemonPlatinumEngine.Data.PokemonDatabase.Get("Pikachu")!, 20));
            Frames(30);
        }
        void Until(System.Func<bool> holds, string what, int most = 900)
        {
            for (int i = 0; i < most && !holds(); i++) Frames(1);
            if (!holds()) Console.WriteLine($"  !! never happened: {what}");
        }
        // Reads on, answering each question with the answer under the cursor
        void ReadOn(string? word = null, string? shot = null)
        {
            for (int i = 0; i < 120 && (Box().IsActive || engine.Choice.IsOpen || game.State == GameState.Dialogue || engine.ScriptRunning); i++)
            {
                if (game.State is not (GameState.Overworld or GameState.Dialogue)) break;
                if (engine.Choice.IsOpen) { Frames(14); engine.Choice.Confirm(); Frames(4); continue; }
                if (!Box().IsActive) { Frames(6); continue; }
                Box().FinishLine(); Frames(2);
                if (Box().IsQuestion) { Frames(4); continue; }
                if (word != null && shot != null && Box().VisibleText.Contains(word)) { Shot(shot); shot = null; }
                Box().Advance(); Frames(2);
            }
        }
        // To the offer's question, the cursor moved down to the answer asked for
        void Choose(int answer)
        {
            game.Interact();
            Frames(3);
            for (int i = 0; i < 200 && !engine.Choice.IsOpen; i++)
            {
                if (Box().IsActive) { Box().FinishLine(); Frames(2); if (!engine.Choice.IsOpen) Box().Advance(); }
                Frames(3);
            }
            Frames(14);
            for (int i = 0; i < answer; i++) engine.Choice.Move(1);
            engine.Choice.Confirm();
            Frames(4);
            ReadOn();
            Until(() => game.State == GameState.Ride, "the game's screen", 300);
        }
        void Baked(params string[] species)
        {
            for (int i = 0; i < 600 && species.Any(s => PokemonSprites.GetBaked(s, SpriteView.Icon) == null); i++) Frames(1);
            Frames(30);
        }
        void Read(string shot, int x, int y)
        {
            At(game.Map.Name, x, y, Direction.Up);
            Frames(30);
            game.LocationSign.Hide();
            game.Interact();
            Frames(3);
            Box().FinishLine();
            Frames(20);
            Shot(shot);
            ReadOn();
        }
        void Leave()
        {
            screen.Confirm();
            Until(() => game.State is GameState.Overworld or GameState.Dialogue, "the field again", 120);
            ReadOn();
        }

        // ---- The Joyful Game Corner: the board, the offer, the skipping game
        Begin("Kanto");
        // Lostelle home and the games running again, as her father says once the story there is done
        game.Story.SetVar("VAR_MAP_SCENE_TWO_ISLAND_JOYFUL_GAME_CORNER", 4);
        At("TwoIsland_JoyfulGameCorner", 1, 2, Direction.Up);
        Frames(30);
        Read("lr01_joyful_board", 1, 2);
        At("TwoIsland_JoyfulGameCorner", 4, 3, Direction.Up);
        Frames(30);
        Choose(0);
        Baked("Pikachu", "Marill", "Snubbull");
        Shot("lr02_rope_briefing");
        screen.Confirm();
        Frames(4);
        var rope = screen.Rope!;
        screen.PlayLink(30, e => e.Autopilot(0.97f));
        Frames(1);
        Shot("lr03_rope");
        for (int f = 0; f < 600 && !rope.IsDone && rope.TogetherTurns == 0; f++) screen.PlayLink(1, e => e.Autopilot(1f));
        screen.PlayLink(3, e => e.Autopilot(1f));
        Frames(1);
        Shot("lr04_all_together");
        for (int f = 0; f < 3000 && !rope.IsDone && rope.Turns < 24; f++) screen.PlayLink(1, e => e.Autopilot(1f));
        // The player's jump left out: the miss, shot while the rope lies still
        for (int f = 0; f < 600 && !rope.Broken && !rope.IsDone; f++) screen.PlayLink(1, _ => AthlonInput.None);
        screen.PlayLink(6, _ => AthlonInput.None);
        Frames(1);
        Shot("lr05_miss");
        screen.PlayLink(int.MaxValue, _ => AthlonInput.None);
        Frames(30);
        Shot("lr06_rope_results");
        Console.WriteLine($"  rope: turns {rope.Turns}, together {rope.TogetherTurns}, score {rope.Score}, prize {screen.Tier}");
        screen.Confirm();
        Frames(30);
        Shot("lr07_prize");
        Leave();
        Console.WriteLine($"  Oran {game.Bag.GetQuantity(PokemonPlatinumEngine.Data.ItemDatabase.Get("Oran Berry")!)}, Sitrus {game.Bag.GetQuantity(PokemonPlatinumEngine.Data.ItemDatabase.Get("Sitrus Berry")!)}, Lum {game.Bag.GetQuantity(PokemonPlatinumEngine.Data.ItemDatabase.Get("Lum Berry")!)}");
        Read("lr08_board_written", 1, 2);

        // ---- Mossdeep: the guide, the berry race
        Begin("Hoenn");
        At("MossdeepCity_GameCorner_1F", 9, 5, Direction.Up);
        Frames(30);
        Choose(1);
        Baked("Dodrio");
        Shot("lr09_berries_briefing");
        screen.Confirm();
        Frames(4);
        var race = screen.Berries!;
        screen.PlayLink(200, e => e.Autopilot(0.97f));
        Frames(1);
        Shot("lr10_berries");
        // The next rotten berry caught on purpose
        var me = race.Peckers[0];
        var rotten = race.Berries.First(b => b.Kind == FallingKind.Rotten && b.Arrive > race.Frames + 20);
        screen.PlayLink(rotten.Arrive - 3 - race.Frames, e => e.Autopilot(0.97f));
        screen.PlayLink(2, _ => AthlonInput.None);
        screen.PlayLink(1, _ => BerryRace.InputFor(rotten.Column));
        screen.PlayLink(6, _ => AthlonInput.None);
        Frames(1);
        Shot("lr11_rotten");
        screen.PlayLink(int.MaxValue, e => e.Autopilot(0.97f));
        Frames(30);
        Shot("lr12_berry_results");
        foreach (int t in race.Ranking)
            Console.WriteLine($"  {(t == 0 ? "player" : race.Teams[t].Name)}: {race.Peckers[t].Score} (ripe {race.Peckers[t].Ripe}, golden {race.Peckers[t].Golden}, rotten {race.Peckers[t].Rotten})");
        Console.WriteLine($"  rotten caught by hand: {me.Rotten > 0}; prize {screen.Tier}");
        screen.Confirm();
        Frames(30);
        Leave();
        Read("lr13_mossdeep_board", 0, 2);
    }
}
