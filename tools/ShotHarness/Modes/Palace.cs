using System;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

partial class Harness
{
    /// <summary>
    /// The League in Voioasa's palace (plan 46 · CP26; not part of <c>all</c>; <c>palace</c>): the seven rooms from the
    /// tile each is come into by (<c>pl00</c> to <c>pl06</c>), a door of the four open once its master is beaten
    /// (<c>pl07</c>), the hall and the throne room after dark (<c>pl08</c>, <c>pl09</c>), then each of the five challenged
    /// through their own script: their band once it is lit (<c>pl_band_&lt;name&gt;</c>) and their battle at its first menu
    /// (<c>pl20</c> to <c>pl24</c>), the first and the Champion's fought to their end (<c>pl25</c>, <c>pl26</c>), and last a
    /// battle with the rival (<c>pl30</c>). It prints whose look each portrait is and the songs heard, from the master's first
    /// word to the menu and as a battle is won.
    /// </summary>
    public void PalaceMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        foreach (var (species, level) in new[] { ("Lynkit", 80), ("Garchomp", 80), ("Lucario", 80) })
            game.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, level));
        FieldRigs.Patient = true;
        Frames(10);
        var story = game.Story;

        void Room(string shot, string map, int x, int y)
        {
            At(map, x, y, Direction.Up);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
        }
        Room("pl00_hall", "Voioasa_PalaceHall", 7, 11);
        Room("pl01_night", "Voioasa_PalaceNightRoom", 6, 10);
        Room("pl02_dance", "Voioasa_PalaceCalusRoom", 6, 10);
        Room("pl03_meadow", "Voioasa_PalaceMeadowRoom", 6, 10);
        Room("pl04_mud", "Voioasa_PalaceMudRoom", 6, 10);
        Room("pl05_throne", "Voioasa_PalaceThroneRoom", 7, 12);
        Room("pl06_hall_of_fame", "Voioasa_PalaceHallOfFame", 6, 10);
        story.Set("FLAG_CARPATHIA_DEFEATED_NOPTEANU");
        Room("pl07_night_the_door_open", "Voioasa_PalaceNightRoom", 7, 5);
        story.Unset("FLAG_CARPATHIA_DEFEATED_NOPTEANU");
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        Room("pl08_hall_after_dark", "Voioasa_PalaceHall", 7, 11);
        Room("pl09_throne_after_dark", "Voioasa_PalaceThroneRoom", 7, 12);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // Into a battle, its band shot on the way, and out of it again without playing it
        void Challenge(string shot)
        {
            for (int i = 0; i < 2400 && game.State != GameState.Battle && !BandLit(); i++)
            {
                if (game.Dialogue.IsActive && game.Dialogue.IsCurrentLineComplete && !game.Dialogue.IsQuestion) { game.Dialogue.Advance(); Frames(2); }
                else Frames(1);
            }
            ShotBand("pl");
            for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Frames(1);
            if (game.State != GameState.Battle) { Console.WriteLine($"  !! never happened: {shot}"); return; }
            Skip(1.6);
            ToMainMenu(game.Battle);
            Shot(shot);
            Console.WriteLine($"  {shot}: {string.Join(", ", AudioManager.Heard)}");
        }
        // The battle on the screen won (each foe left a single HP), to the victory's song and the prize
        void WonOver(string shot)
        {
            var fight = game.Battle;
            AudioManager.SetHeard(null);
            for (int guard = 0; guard < 300 && !fight.IsBattleOver; guard++)
            {
                if (fight.HUD.MenuState == BattleMenuState.Main)
                {
                    foreach (var foe in fight.EnemyParty.Members) foe.CurrentHP = Math.Min(foe.CurrentHP, 1);
                    var lead = fight.PlayerPokemon;
                    lead.CurrentHP = lead.MaxHP;
                    foreach (var move in lead.Moves) move.CurrentPP = move.MaxPP;
                    var target = fight.EnemyPokemon;
                    fight.SelectMainMenuOption(0);
                    // (the next of its hits each turn, so one shut by a Cursed Body or a tale is passed over)
                    var hits = lead.Moves.Where(m => m.Data.Category != MoveCategory.Status
                        && TypeChart.GetEffectiveness(m.Data.Type, target.PrimaryType, target.SecondaryType) > 0f).ToList();
                    fight.SelectMove(hits.Count == 0 ? 0 : lead.Moves.IndexOf(hits[guard % hits.Count]));
                }
                else if (AudioManager.Heard.Any(h => h.Contains("/victory_"))) break;
                else Confirm(fight);
                Skip(0.5);
            }
            Shot(shot);
            Console.WriteLine($"  {shot}: {string.Join(", ", AudioManager.Heard)}");
        }
        void Again()
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.LocationSign.Hide();
            foreach (var species in new[] { "Lynkit", "Garchomp", "Lucario" }) game.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, 80));
            Frames(4);
        }
        foreach (var (shot, map, x) in new[]
        {
            ("pl20_costache_battle", "Voioasa_PalaceNightRoom", 6), ("pl21_ion_battle", "Voioasa_PalaceCalusRoom", 6),
            ("pl22_rodica_battle", "Voioasa_PalaceMeadowRoom", 6), ("pl23_dumitru_battle", "Voioasa_PalaceMudRoom", 6),
            ("pl24_ruxandra_battle", "Voioasa_PalaceThroneRoom", 7)
        })
        {
            Again();
            var master = MapDatabase.Get(map).Everyone.First(n => !string.IsNullOrEmpty(n.Script));
            At(map, x, master.GridY + 1, Direction.Up);
            Frames(30);
            AudioManager.SetHeard(null);
            game.Interact();
            Challenge(shot);
            if (shot.StartsWith("pl20")) WonOver("pl25_costache_beaten");
            if (shot.StartsWith("pl24")) WonOver("pl26_ruxandra_beaten");
        }

        // The rival, for his song: the road's battle fought from where a new game stands
        Again();
        var rival = TrainerDatabase.Get("carpathia_rival_road_a", "carpathia")!;
        var radu = new Trainer { Id = rival.Id };
        TrainerDatabase.Fill(radu, rival);
        AudioManager.SetHeard(null);
        game.StartTrainerBattle(new PokemonPlatinumEngine.Overworld.NPC { Name = radu.Name, NpcType = "Radu", TrainerData = radu });
        Challenge("pl30_rival_battle");
    }
}
