using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    /// <summary>
    /// After Paldea's Hall of Fame (plan 34 · PD9; the <c>paldea</c> mode with <c>PALDEA_ONLY=postgame</c>, which runs it
    /// alone): the Academy Ace Tournament's desk asked (<c>pd90_ace_desk</c>), the first round's opponent on the battle
    /// court (<c>pd91_ace_court</c>) and the round's battle at its menu (<c>pd92_ace_match</c>), through the game's own
    /// scripts; and a black crystal on the open map by day and after dark (<c>pd93_black_crystal</c>,
    /// <c>pd93n_black_crystal</c>), the day moved on until a crystal lights with six or seven stars.
    /// </summary>
    void PaldeaPostgame(OpenMap paldea)
    {
        foreach (string flag in new[] { "FLAG_PALDEA_WAY_HOME", "PaldeaHallOfFame", Raids.AceTitleFlag }) game.Story.Set(flag);
        game.Story.SetBadges(RegionDatabase.Paldea, 0xFF);
        game.Party.Clear();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 80));

        // Reads to a question or a state; questions are answered yes
        bool Until(Func<bool> stop)
        {
            for (int i = 0; i < 3000; i++)
            {
                if (game.Dialogue.IsActive) { game.Dialogue.FinishLine(); Frames(2); }
                if (stop()) { Frames(20); return true; }
                if (engine.Choice.IsOpen) { engine.Choice.Confirm(); Frames(4); continue; }
                if (game.Dialogue.IsActive) { game.Dialogue.Advance(); Frames(2); continue; }
                Frames(2);
            }
            return false;
        }

        // Stands the player a tile or two from whoever runs a script and speaks to them
        bool Speak(string room, string script)
        {
            var map = MapDatabase.Get(room);
            game.Place(map, 1, 1, Direction.Down);
            game.ArriveOnMap();
            Frames(10);
            var who = map.NPCs.FirstOrDefault(n => n.Script == script);
            if (who == null) { Console.WriteLine($"!! nobody runs {script} in {room}"); return false; }
            foreach (var (dx, dy, facing) in new[] { (0, 1, Direction.Up), (0, 2, Direction.Up), (-1, 0, Direction.Right), (1, 0, Direction.Left), (0, -1, Direction.Down) })
            {
                if (!map.IsWalkable(who.GridX + dx, who.GridY + dy)) continue;
                game.Player.SetPosition(who.GridX + dx, who.GridY + dy, facing);
                Frames(40);
                game.LocationSign.Hide();
                game.Interact();
                Frames(10);
                if (engine.ScriptRunning || game.Dialogue.IsActive)
                {
                    Console.WriteLine($"  {script}: {who.Name} at {who.GridX},{who.GridY} as {who.NpcType}");
                    return true;
                }
            }
            Console.WriteLine($"!! {script} couldn't be spoken to in {room}");
            return false;
        }

        if (Speak("Mesagoza_AcademyHall", "AceDesk"))
        {
            if (Until(() => engine.Choice.IsOpen)) Shot("pd90_ace_desk");
            engine.Choice.Confirm(); Frames(4);
            if (Until(() => game.Map.Name == "Mesagoza_AceCourt" && !engine.ScriptRunning && !game.Dialogue.IsActive))
            {
                Frames(60);
                game.LocationSign.Hide();
                Frames(10);
                Shot("pd91_ace_court");
                Console.WriteLine($"  the draw: round {game.Story.Var("VAR_PALDEA_ACE")}, first {game.Story.Var("VAR_PALDEA_ACE_FIRST")}, second {game.Story.Var("VAR_PALDEA_ACE_SECOND")}, final {game.Story.Var("VAR_PALDEA_ACE_FINAL")}; on the court {string.Join(", ", game.Map.NPCs.Select(n => $"{n.Name}@{n.GridX},{n.GridY}"))}");
            }
            else Console.WriteLine($"!! the court never came: {game.Map.Name}");
            if (Speak("Mesagoza_AceCourt", "Match"))
            {
                if (Until(() => game.State == GameState.Battle) && game.Battle is { } battle)
                {
                    ToMainMenu(battle);
                    Shot("pd92_ace_match");
                    Console.WriteLine($"  the match: {battle.Trainers.FirstOrDefault()?.TrainerClass} {battle.Trainers.FirstOrDefault()?.Name}, {battle.EnemyPokemon.DisplayName} level {battle.EnemyPokemon.Level}");
                    game.Battle = null;
                }
                else Console.WriteLine("!! no match began");
                engine.Drive.Flow.Runner.Abort();
                game.State = GameState.Overworld;
            }
        }

        // A black crystal on the open map: the day moved on until one of the twelve lights with six or seven stars
        int version = Math.Max(1, game.Story.Var("VAR_PALDEA_VERSION"));
        int stars = Raids.TeraMostStarsOf(game.Story);
        uint day = game.Flow.Encounters.DailyNumber;
        RaidDenFile? black = null;
        for (int d = 0; d < 400 && black == null; d++)
        {
            uint at = day + (uint)d;
            black = Raids.Paldea.Dens.FirstOrDefault(c => Raids.CrystalStandsUpTo(c, at, version, stars, false)
                && Raids.CrystalTodayUpTo(c, at, version, stars).Stars >= 7 && paldea.Triggers.Any(t => t.Name == "crystal_" + c.Id));
            if (black != null) game.Flow.Encounters.DailyNumber = at;
        }
        if (black == null) { Console.WriteLine("!! no black crystal in 400 days"); return; }
        var trigger = paldea.Triggers.First(t => t.Name == "crystal_" + black.Id);
        double cx = trigger.Shape.Base.X / 1000.0, cz = trigger.Shape.Base.Z / 1000.0;
        var today = Raids.CrystalTodayUpTo(black, game.Flow.Encounters.DailyNumber, version, stars);
        foreach (var (shot, night) in new[] { ("pd93_black_crystal", false), ("pd93n_black_crystal", true) })
        {
            var hour = engine.Settings.TimeOfDay;
            if (night)
            {
                engine.Settings.TimeOfDay = TimeOfDay.Night;
                engine.ApplySettings(window: false);
            }
            var at = OnLabGround(paldea, cx, cz + 9, 90, 0);
            PutInLab(paldea, at, 180, 180);
            game.LocationSign.Hide();
            Frames(60);
            Shot(shot);
            Console.WriteLine($"  {shot}: crystal {black.Id} at ({cx}, {cz}) holds a {today.Species} of {today.Stars} stars, Tera {today.Tera}, {stars} stars at most");
            if (night)
            {
                engine.Settings.TimeOfDay = hour;
                engine.ApplySettings(window: false);
            }
        }
    }
}
