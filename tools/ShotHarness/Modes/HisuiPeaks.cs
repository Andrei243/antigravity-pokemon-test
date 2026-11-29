using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    /// <summary>
    /// Hisui's newest places (plan 23 · Z20, second part; not part of <c>all</c>; <c>hisuipeaks</c>): the Coronet Highlands,
    /// their camp and the Sacred Plaza with the Noble Electrode (<c>hp01</c> to <c>hp09</c>), the Alabaster Icelands, their
    /// camp and the Icepeak Arena with the Noble Avalugg (<c>hp10</c> to <c>hp18</c>), the two places after dark
    /// (<c>hp19</c>, <c>hp20</c>), and the two staged lead-ins before battle, each under its bars, at its lines, at the
    /// battle's menu and in the field afterwards: the Temple of Sinnoh's Dialga (<c>hp30</c> on) and the Brava Arena's
    /// Enamorus (<c>hp40</c> on). It prints where each person stands. The story's flags are set by hand.
    /// </summary>
    public void HisuiPeaksMode()
    {
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        var story = game.Story;
        story.SetVar("VAR_HISUI_STORY", 9);
        foreach (string flag in new[] { "FLAG_HAS_POKEDEX", "FLAG_HISUI_SURVEY_CORPS", "FLAG_HISUI_MIRELANDS_OPEN", "FLAG_HISUI_CAMP_CRIMSON",
                     "FLAG_HISUI_KLEAVOR_WORD", "FLAG_HISUI_KLEAVOR_CALMED", "FLAG_HISUI_LILLIGANT_WORD", "FLAG_HISUI_LILLIGANT_CALMED",
                     "FLAG_HISUI_ARCANINE_CALMED", "FLAG_HISUI_HIGHLANDS_OPEN", "FLAG_HISUI_ICELANDS_OPEN" })
            story.Set(flag);
        game.Party.Members.Clear();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Decidueye")!, 70));
        Frames(20);

        // Reads the script on until it ends or a battle begins, shooting the line numbered `at`
        void ReadOn(string? shotAt = null, int at = -1, int most = 1500)
        {
            int line = 0;
            for (int i = 0; i < most && game.State != GameState.Battle && (engine.ScriptRunning || game.Dialogue.IsActive || game.State == GameState.Dialogue); i++)
            {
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

        void Visit(string shot, string map, int x, int y, Direction facing)
        {
            At(map, x, y, facing);
            game.LocationSign.Hide();
            Frames(100);
            Shot(shot);
            var area = game.Map.AreaAt(x, y);
            Console.WriteLine($"  {shot}: {map} {x},{y} ({area?.Key}), walkable {game.Map.IsWalkable(x, y)}, behaviour {game.Map.BehaviourAt(x, y)}");
        }

        void People(string map, string place, params string[] names)
        {
            var m = MapDatabase.Get(map);
            foreach (string name in names)
                Console.WriteLine(m.FindPerson(name, place) is { } p
                    ? $"  {place}.{name}: {p.GridX},{p.GridY}, on the map {m.NPCs.Contains(p)}"
                    : $"!! {place} has no {name}");
        }

        // The camp's first arrival: the scout's scene (the player walks up three tiles to the scout)
        void Camp(string map, string shot)
        {
            At(map, 47, 88, Direction.Up);
            game.LocationSign.Hide();
            game.ArriveOnMap();
            for (int i = 0; i < 300 && !game.Dialogue.IsActive; i++) Frames(2);
            ReadOn(shot, 1);
            Frames(20);
        }

        // A Noble's arena from below its warden, the warden's word and the fight's first charge
        void Arena(string map, int x, string shot, string chargeShot)
        {
            Visit(shot, map, x, 10, Direction.Up);
            game.Interact();
            Frames(4);
            ReadOn();
            if (game.Noble is not { } fight) { Console.WriteLine("!! no Noble's fight began"); return; }
            Console.WriteLine($"  fight: {fight.Species} at {fight.At}, clearing {fight.Arena}");
            var me = new Vector2(x, 7);
            for (int frame = 0; frame < 60 * 20 && game.Noble is { } f; frame++)
            {
                int px = (int)MathF.Round(me.X), py = (int)MathF.Round(me.Y);
                if (game.Player.GridX != px || game.Player.GridY != py) game.Place(game.Map, px, py, Direction.Up);
                Frames(1);
                if (f.Phase == NoblePhase.Winding && f.PhaseShare > 0.7f) { Shot(chargeShot); return; }
            }
        }

        // ---- The Coronet Highlands
        People("CoronetHighlands", "coronet_base_camp", "warden", "keeper", "scout");
        Camp("CoronetHighlands", "hp01_highlands_camp_scene");
        Visit("hp02_highlands_camp", "CoronetHighlands", 47, 86, Direction.Up);
        Visit("hp03_highlands_meadows", "CoronetHighlands", 24, 66, Direction.Up);
        Visit("hp04_highlands_stream", "CoronetHighlands", 68, 52, Direction.Right);
        Visit("hp05_highlands_pool", "CoronetHighlands", 66, 70, Direction.Right);
        Visit("hp06_highlands_snow", "CoronetHighlands", 64, 15, Direction.Up);
        People("CoronetHighlands", "coronet_highlands", "guard");
        Visit("hp07_temple_guard", "CoronetHighlands", 47, 18, Direction.Up);
        People("CoronetHighlands", "coronet_plaza", "electrode", "warden");
        Arena("CoronetHighlands", 17, "hp08_sacred_plaza", "hp09_electrode_charge");

        // ---- The Alabaster Icelands (a new map: the Noble's fight above is left behind)
        People("AlabasterIcelands", "alabaster_base_camp", "warden", "keeper", "scout");
        Camp("AlabasterIcelands", "hp10_icelands_camp_scene");
        Visit("hp11_icelands_camp", "AlabasterIcelands", 47, 86, Direction.Up);
        Visit("hp12_icelands_snowfield", "AlabasterIcelands", 47, 52, Direction.Up);
        Visit("hp13_icelands_lake", "AlabasterIcelands", 30, 46, Direction.Left);
        Visit("hp14_icelands_north", "AlabasterIcelands", 47, 14, Direction.Up);
        People("AlabasterIcelands", "alabaster_icepeak", "avalugg", "warden");
        Arena("AlabasterIcelands", 78, "hp17_icepeak_arena", "hp18_avalugg_charge");

        // ---- After dark
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        Visit("hp19_highlands_night", "CoronetHighlands", 47, 18, Direction.Up);
        Visit("hp20_icelands_night", "AlabasterIcelands", 47, 52, Direction.Up);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // ---- The two staged lead-ins
        void LeadIn(string prefix, string map, string place, string who, int x, int y, string[] lineShots)
        {
            Visit($"{prefix}0_before", map, x, y, Direction.Up);
            People(map, place, who);
            game.Interact();
            // Under the bars, before the first line
            for (int i = 0; i < 400 && !game.Dialogue.IsActive; i++)
            {
                Frames(1);
                if (i == 80) Shot($"{prefix}1_under_bars");
            }
            for (int line = 0; line < lineShots.Length && game.Dialogue.IsActive; line++)
            {
                game.Dialogue.FinishLine();
                Frames(3);
                Shot(lineShots[line]);
                game.Dialogue.Advance();
                for (int i = 0; i < 200 && !game.Dialogue.IsActive && game.State != GameState.Battle; i++) Frames(1);
            }
            ReadOn();
            for (int i = 0; i < 600 && game.State != GameState.Battle; i++) Frames(1);
            if (game.State != GameState.Battle) { Console.WriteLine($"!! {place}: no battle began"); return; }
            var battle = game.Battle;
            Skip(1.0);
            ToMainMenu(battle);
            Console.WriteLine($"  battle: {battle.EnemyPokemon?.Species.Name} {battle.EnemyPokemon?.Form} level {battle.EnemyPokemon?.Level}");
            Shot($"{prefix}4_battle");
            for (int guard = 0; guard < 400 && !battle.IsBattleOver; guard++)
            {
                if (battle.HUD.MenuState == PokemonPlatinumEngine.Battle.BattleMenuState.Main)
                {
                    foreach (var slot in battle.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                    if (battle.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                    battle.PlayerPokemon!.CurrentHP = battle.PlayerPokemon.MaxHP;
                    battle.SelectMainMenuOption(0);
                    battle.SelectMove(Math.Max(0, battle.PlayerPokemon.Moves.FindIndex(m => m.Data.Category != PokemonPlatinumEngine.Data.MoveCategory.Status)));
                }
                else Confirm(battle);
                Skip(0.5);
            }
            for (int i = 0; i < 1500 && !FieldAgain(); i++) Frames(1);
            // What is said once the battle is over, the first two lines of it shot
            for (int i = 0; i < 400 && !game.Dialogue.IsActive && engine.ScriptRunning; i++) Frames(2);
            if (game.Dialogue.IsActive) ReadOn($"{prefix}5_after_line", 1);
            Frames(60);
            Shot($"{prefix}6_field_after");
            Console.WriteLine($"  after: script running {engine.ScriptRunning}, player {game.Player.GridX},{game.Player.GridY}");
            People(map, place, who);
        }

        story.Set("FLAG_HISUI_ELECTRODE_CALMED");
        story.Set("FLAG_HISUI_AVALUGG_CALMED");
        LeadIn("hp3", "CoronetHighlands", "coronet_temple", "lord", 47, 7, new[] { "hp32_lord_line", "hp33_lord_roar" });
        People("CoronetHighlands", "coronet_temple", "laventon");
        Console.WriteLine($"  temple done: {story.Has("FLAG_HISUI_TEMPLE_DONE")}, hall of fame {story.Has("HisuiHallOfFame")}");
        story.Set("HisuiHallOfFame");
        LeadIn("hp4", "CrimsonMirelands", "crimson_brava", "enamorus", 12, 6, new[] { "hp42_enamorus_line", "hp43_enamorus_circles" });
    }
}
