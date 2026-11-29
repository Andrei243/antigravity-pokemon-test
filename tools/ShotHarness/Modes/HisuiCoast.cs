using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

partial class Harness
{
    /// <summary>
    /// Hisui's next Nobles and the Cobalt Coastlands (plan 23 · Z20, first part; not part of <c>all</c>): the professor's word
    /// of Lilligant (<c>wh30</c>), the Brava Arena (<c>wh31</c>), Lilligant's fight with its line laid (<c>wh32</c>), the
    /// Lilligant battle (<c>wh33</c>) and calmed (<c>wh34</c>); the professor's word of the Coastlands (<c>wh35</c>), the
    /// gate's question (<c>wh36</c>), the Coastlands Camp's scene (<c>wh37</c>), the beach, the tide pool and the sea
    /// (<c>wh38</c> to <c>wh40</c>), the bridge to Firespit Island (<c>wh41</c>), the island and its warden (<c>wh42</c>),
    /// Arcanine's fight (<c>wh43</c>) and the Coastlands after dark (<c>wh44</c>).
    /// </summary>
    public void HisuiCoastMode()
    {
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        var story = game.Story;
        story.SetVar("VAR_HISUI_STORY", 9);
        foreach (string flag in new[] { "FLAG_HAS_POKEDEX", "FLAG_HISUI_SURVEY_CORPS", "FLAG_HISUI_MIRELANDS_OPEN", "FLAG_HISUI_CAMP_CRIMSON",
                     "FLAG_HISUI_KLEAVOR_WORD", "FLAG_HISUI_KLEAVOR_CALMED", "FLAG_HISUI_GOT_PEAT_BLOCK" })
            story.Set(flag);
        game.Party.Members.Clear();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Decidueye")!, 44));
        // Research enough for rank 4 (sixty points: thirty species met and caught)
        foreach (var entry in Pokedex.Entries(HisuiRank.Dex).Take(30))
        {
            game.Pokedex.Research.Tell(entry.Species, ResearchKind.Met);
            game.Pokedex.Research.Tell(entry.Species, ResearchKind.Caught);
        }
        Console.WriteLine($"rank: {HisuiRank.Of(game.Pokedex.Research)} (score {HisuiRank.ScoreOf(game.Pokedex.Research)})");
        Frames(20);

        void ReadOn(string? shotAt = null, int at = -1, int most = 1500)
        {
            int line = 0;
            for (int i = 0; i < most && (engine.ScriptRunning || game.Dialogue.IsActive || game.State == GameState.Dialogue); i++)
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

        // ---- The professor's word of Lilligant
        At("ObsidianFieldlands", 45, 83, Direction.Up);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        Frames(4);
        ReadOn("wh30_lilligant_word", 1);
        Console.WriteLine($"word: FLAG_HISUI_LILLIGANT_WORD {story.Has("FLAG_HISUI_LILLIGANT_WORD")}, objective {Objectives.Current(story, RegionDatabase.Hisui)?.Name}");

        // ---- The Brava Arena and Lilligant's fight
        At("CrimsonMirelands", 17, 10, Direction.Up);
        game.LocationSign.Hide();
        Frames(30);
        Shot("wh31_brava_arena");
        game.Interact();
        Frames(4);
        ReadOn();
        Console.WriteLine($"fight: {(game.Noble is { } lf ? $"{lf.Species} at {lf.At}, clearing {lf.Arena}" : "!! none began")}");
        CalmTheNoble(new Vector2(17, 7), "wh32_lilligant_charge", "wh33_lilligant_battle");
        Frames(4);
        ReadOn("wh34_lilligant_calmed", 1);
        Console.WriteLine($"calmed: FLAG_HISUI_LILLIGANT_CALMED {story.Has("FLAG_HISUI_LILLIGANT_CALMED")}, Sun Stone {game.Bag.GetQuantity(ItemDatabase.Get("Sun Stone")!)}, objective {Objectives.Current(story, RegionDatabase.Hisui)?.Name}");

        // ---- The professor's word of the Coastlands, and the gate
        At("ObsidianFieldlands", 45, 83, Direction.Up);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        Frames(4);
        ReadOn("wh35_coastlands_word", 1);
        Console.WriteLine($"word: FLAG_HISUI_COASTLANDS_OPEN {story.Has("FLAG_HISUI_COASTLANDS_OPEN")}");
        At("JubilifeVillage", 47, 11, Direction.Up);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        for (int i = 0; i < 200 && !engine.Choice.IsOpen; i++) { if (game.Dialogue.IsActive) game.Dialogue.FinishLine(); Frames(2); }
        engine.Choice.Move(1);
        engine.Choice.Move(1);
        Frames(6);
        Shot("wh36_gate_coastlands");
        engine.Choice.Confirm();
        Frames(2);
        ReadOn();
        for (int i = 0; i < 300 && game.Map.Name != "CobaltCoastlands"; i++) Frames(2);
        Frames(30);
        // The camp's first arrival: the scout's scene
        for (int i = 0; i < 300 && !game.Dialogue.IsActive; i++) Frames(2);
        ReadOn("wh37_coastlands_camp", 1);
        Console.WriteLine($"camp: on {game.Map.Name} at {game.Player.GridX},{game.Player.GridY}, FLAG_HISUI_CAMP_COBALT {story.Has("FLAG_HISUI_CAMP_COBALT")}, objective {Objectives.Current(story, RegionDatabase.Hisui)?.Name}");

        // ---- The Coastlands
        foreach (var (name, x, y, dir) in new[] { ("wh38_coastlands_meadows", 22, 50, Direction.Up), ("wh39_coastlands_beach", 60, 50, Direction.Right),
                     ("wh40_coastlands_tidepool", 14, 66, Direction.Up), ("wh41_firespit_bridge", 66, 16, Direction.Right) })
        {
            At("CobaltCoastlands", x, y, dir);
            game.LocationSign.Hide();
            Frames(40);
            Shot(name);
        }
        At("CobaltCoastlands", 77, 17, Direction.Up);
        game.LocationSign.Hide();
        Frames(30);
        Shot("wh42_firespit_island");
        game.Interact();
        Frames(4);
        ReadOn();
        Console.WriteLine($"fight: {(game.Noble is { } af ? $"{af.Species} at {af.At}, clearing {af.Arena}" : "!! none began")}");
        CalmTheNoble(new Vector2(80, 15), "wh43_arcanine_charge", null);
        Frames(4);
        ReadOn();
        Console.WriteLine($"calmed: FLAG_HISUI_ARCANINE_CALMED {story.Has("FLAG_HISUI_ARCANINE_CALMED")}, Fire Stone {game.Bag.GetQuantity(ItemDatabase.Get("Fire Stone")!)}, objective {Objectives.Current(story, RegionDatabase.Hisui)?.Name}");

        // ---- After dark
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        At("CobaltCoastlands", 50, 30, Direction.Right);
        game.LocationSign.Hide();
        Frames(60);
        Shot("wh44_coastlands_night");
    }

    /// <summary>A Noble's fight played to its end: balms thrown between its charges, its line stepped off, the stun battled and won.</summary>
    private void CalmTheNoble(Vector2 start, string chargeShot, string? battleShot)
    {
        if (game.Noble is not { } fight) return;
        var map = game.Map;
        var me = start;
        void Stand(Vector2 at)
        {
            int x = (int)MathF.Round(at.X), y = (int)MathF.Round(at.Y);
            var d = game.Noble is { } f ? f.At - new Vector2(x, y) : Vector2.UnitY;
            var facing = MathF.Abs(d.X) > MathF.Abs(d.Y) ? (d.X > 0 ? Direction.Right : Direction.Left) : (d.Y > 0 ? Direction.Down : Direction.Up);
            if (game.Player.GridX != x || game.Player.GridY != y || game.Player.Facing != facing) game.Place(map, x, y, facing);
        }
        void Press() { InputManager.Feed(ActionFrame.Press(GameAction.LetsGo)); Frames(1); InputManager.Feed(null); }
        Stand(me);
        bool shotWind = false, shotBattle = false;
        float lastThrow = -9f;
        for (int frame = 0; frame < 60 * 240 && game.Noble != null; frame++)
        {
            var f = game.Noble!;
            if (f.BattleWanted || game.State != GameState.Overworld) Frames(1);
            else if (f.Phase == NoblePhase.Winding) { me = NobleFight.Dodge(f, me); Stand(me); }
            else Stand(me);
            if (!shotWind && f.Phase == NoblePhase.Winding && f.PhaseShare > 0.7f) { Shot(chargeShot); shotWind = true; }
            if (f.BattleWanted || game.State != GameState.Overworld) { }
            else if (f.Phase == NoblePhase.Stunned) { if (f.PhaseShare > 0.15f) Press(); else Frames(1); }
            else if (shotWind && f.Phase is NoblePhase.Watching or NoblePhase.Recovering or NoblePhase.Winding && f.Time - lastThrow > NobleFight.ThrowGap + 0.05f && f.Balm == null)
            {
                lastThrow = f.Time;
                Press();
            }
            else Frames(1);

            if (game.State == GameState.Battle)
            {
                var battle = game.Battle;
                Skip(1.0);
                ToMainMenu(battle);
                if (!shotBattle && battleShot != null) { Shot(battleShot); shotBattle = true; }
                Console.WriteLine($"  battle: {battle.EnemyPokemon?.Species.Name} {battle.EnemyPokemon?.Form} level {battle.EnemyPokemon?.Level}, frenzy {f.Frenzy}");
                for (int guard = 0; guard < 400 && !battle.IsBattleOver; guard++)
                {
                    if (battle.HUD.MenuState == BattleMenuState.Main)
                    {
                        foreach (var slot in battle.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                        if (battle.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                        battle.PlayerPokemon!.CurrentHP = battle.PlayerPokemon.MaxHP;
                        battle.SelectMainMenuOption(0);
                        battle.SelectMove(Math.Max(0, battle.PlayerPokemon.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status)));
                    }
                    else Confirm(battle);
                    Skip(0.5);
                }
                for (int i = 0; i < 1500 && !FieldAgain(); i++) Frames(1);
                Frames(10);
                me = start;
            }
            if (engine.ScriptRunning) break;
        }
        Console.WriteLine($"  end: noble {(game.Noble == null ? "over" : "still on")}, frenzy left {fight.Frenzy}, strikes {fight.Strikes}, balms {fight.BalmsLeft}, end {fight.End}");
    }
}
